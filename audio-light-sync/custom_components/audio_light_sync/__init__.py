"""Local-only webhook bridge from PC bass events to one Home Assistant light."""

import asyncio
import json
import logging
import time

from aiohttp import web

from homeassistant.components import webhook
from homeassistant.const import Platform
from homeassistant.exceptions import HomeAssistantError

from .const import CONF_LIGHT_ENTITY, CONF_WEBHOOK_ID, DOMAIN, NUMBER_SETTINGS
from .frontend import async_register_card, async_remove_card
from .protocol import Controls, ProtocolError, Receiver

_LOGGER = logging.getLogger(__name__)
PLATFORMS = (Platform.NUMBER, Platform.SWITCH)
MAX_BODY = 1024
MIN_COMMAND_GAP = 0.25


class AudioLightSyncRuntime:
    """One receiver and a coalescing light command sender."""

    def __init__(self, hass, entry):
        self.hass = hass
        self.entry = entry
        self.receiver = Receiver()
        self.lock = asyncio.Lock()
        self.last_command_at = float("-inf")
        self.applied = None
        self.pending = None
        self.sender_task = None
        self.watchdog_task = None

    def value(self, key):
        return self.entry.options.get(key, NUMBER_SETTINGS[key][4])

    @property
    def enabled(self):
        return self.entry.options.get("enabled", False)

    def controls(self):
        keys = ("noise_milli", "peak_milli", "trigger_percent",
                "release_percent", "agc_seconds", "pulse_hold_seconds")
        return Controls(self.enabled,
                        self.entry.options.get("settings_version", 0),
                        {key: self.value(key) for key in keys})

    async def set_value(self, key, value):
        """Persist HA entity changes; reject impossible threshold combinations."""
        async with self.lock:
            options = {**self.entry.options, key: value}
            options["settings_version"] = options.get("settings_version", 0) + 1
            probe = {name: options.get(name, spec[4])
                     for name, spec in NUMBER_SETTINGS.items()}
            try:
                Controls(options.get("enabled", False),
                         options["settings_version"],
                         {name: probe[name] for name in (
                             "noise_milli", "peak_milli", "trigger_percent",
                             "release_percent", "agc_seconds",
                             "pulse_hold_seconds")})
            except ValueError as exc:
                raise HomeAssistantError(str(exc)) from exc
            self.hass.config_entries.async_update_entry(self.entry, options=options)
            if key == "enabled" and not value:
                self._queue("rest")
            elif (key in ("rest_hue", "rest_brightness", "pulse_hue",
                          "pulse_brightness") and self.enabled
                  and self.receiver.last_seen is not None):
                self._queue(self.receiver.state, force=True)

    async def handle(self, hass, webhook_id, request):
        """Return the settings snapshot in reply to a valid local request."""
        if request.content_type != "application/json":
            return web.Response(status=415)
        raw = await request.content.read(MAX_BODY + 1)
        if len(raw) > MAX_BODY:
            return web.Response(status=413)
        try:
            message = json.loads(raw)
        except (UnicodeError, ValueError):
            return web.Response(status=400)
        async with self.lock:
            try:
                response, action = self.receiver.receive(
                    message, time.monotonic(), self.controls())
            except (ProtocolError, ValueError):
                return web.Response(status=400)
            if action is not None:
                self._queue(action)
            elif self.applied is None and self.enabled:
                # After an HA restart, reset a light left at pulse by the old run.
                self._queue("rest")
        return web.json_response(response)

    def _queue(self, state, *, force=False):
        self.pending = (state, force)
        if self.sender_task is None or self.sender_task.done():
            self.sender_task = asyncio.create_task(self._flush())

    async def _flush(self):
        while self.pending is not None:
            gap = MIN_COMMAND_GAP - (time.monotonic() - self.last_command_at)
            if gap > 0:
                await asyncio.sleep(gap)
            state, force = self.pending
            self.pending = None
            if state == self.applied and not force:
                continue
            await self._send_light(state)

    async def _send_light(self, state):
        prefix = "pulse" if state == "pulse" else "rest"
        data = {
            "entity_id": self.entry.data[CONF_LIGHT_ENTITY],
            "hs_color": [round(self.value(f"{prefix}_hue")), 100],
            "brightness_pct": round(self.value(f"{prefix}_brightness")),
        }
        try:
            await self.hass.services.async_call("light", "turn_on", data,
                                                blocking=False)
        except HomeAssistantError:
            _LOGGER.warning("Could not apply audio light state")
        else:
            self.applied = state
            self.last_command_at = time.monotonic()

    async def _watchdog(self):
        while True:
            await asyncio.sleep(0.5)
            async with self.lock:
                action = self.receiver.expire(time.monotonic())
                if action is not None:
                    self._queue(action)

    async def close(self):
        for task in (self.watchdog_task, self.sender_task):
            if task is not None:
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
        if self.applied == "pulse":
            await self._send_light("rest")


async def async_setup_entry(hass, entry):
    runtime = AudioLightSyncRuntime(hass, entry)
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = runtime
    webhook.async_register(hass, DOMAIN, entry.title,
                           entry.data[CONF_WEBHOOK_ID], runtime.handle,
                           local_only=True, allowed_methods=("POST",))
    runtime.watchdog_task = asyncio.create_task(runtime._watchdog())
    try:
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    except Exception:
        webhook.async_unregister(hass, entry.data[CONF_WEBHOOK_ID])
        await runtime.close()
        hass.data[DOMAIN].pop(entry.entry_id, None)
        raise
    try:
        await async_register_card(hass)
    except Exception:
        _LOGGER.exception("Could not register Audio Light Sync dashboard card")
    return True


async def async_unload_entry(hass, entry):
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    webhook.async_unregister(hass, entry.data[CONF_WEBHOOK_ID])
    await hass.data[DOMAIN].pop(entry.entry_id).close()
    return True


async def async_remove_entry(hass, entry):
    """Clean up the dashboard resource when the integration is deleted."""
    try:
        await async_remove_card(hass)
    except Exception:
        _LOGGER.exception("Could not remove Audio Light Sync dashboard resource")
