"""Enable or disable PC music pulses from Home Assistant."""

from homeassistant.components.switch import SwitchEntity
from homeassistant.helpers.device_registry import DeviceInfo

from .const import DOMAIN


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([AudioLightSyncSwitch(entry, hass.data[DOMAIN][entry.entry_id])])


class AudioLightSyncSwitch(SwitchEntity):
    """Turn the music ring on or off."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_translation_key = "enabled"

    def __init__(self, entry, runtime):
        self._runtime = runtime
        self._attr_unique_id = f"{entry.entry_id}_enabled"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            translation_key="audio_light_sync",
        )

    @property
    def is_on(self):
        return self._runtime.enabled

    async def async_turn_on(self, **kwargs):
        await self._runtime.set_value("enabled", True)
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs):
        await self._runtime.set_value("enabled", False)
        self.async_write_ha_state()
