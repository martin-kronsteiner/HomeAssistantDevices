"""Serve the bundled dashboard card and register it without manual uploads."""

from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url, remove_extra_js_url
from homeassistant.components.http import StaticPathConfig

from .const import DOMAIN

CARD_PATH = "/audio_light_sync_static/audio-light-sync-card.js"
CARD_VERSION = "0.1.8"
CARD_URL = f"{CARD_PATH}?v={CARD_VERSION}"


async def async_register_card(hass):
    """Make the card available in storage and YAML dashboard resource modes."""
    data = hass.data.setdefault(DOMAIN, {})
    if not data.get("card_path_registered"):
        path = Path(__file__).parent / "frontend" / "audio-light-sync-card.js"
        await hass.http.async_register_static_paths(
            [StaticPathConfig(CARD_PATH, str(path), True)]
        )
        data["card_path_registered"] = True

    lovelace = hass.data.get("lovelace")
    if lovelace is None or lovelace.resource_mode != "storage":
        # YAML resources are read-only; the frontend loads this module itself.
        if not data.get("card_extra_registered"):
            add_extra_js_url(hass, CARD_URL)
            data["card_extra_registered"] = True
        return

    resources = lovelace.resources
    # HA may load this collection lazily. Read it before creating an item so
    # registering our card cannot replace an existing user's resource list.
    await resources.async_get_info()
    for item in resources.async_items():
        if item.get("url", "").split("?", 1)[0] == CARD_PATH:
            if item["url"] != CARD_URL or item.get("res_type") != "module":
                await resources.async_update_item(
                    item["id"], {"res_type": "module", "url": CARD_URL}
                )
            return
    await resources.async_create_item({"res_type": "module", "url": CARD_URL})


async def async_remove_card(hass):
    """Drop the resource if the integration is removed from HA."""
    data = hass.data.get(DOMAIN, {})
    if data.pop("card_extra_registered", False):
        remove_extra_js_url(hass, CARD_URL)
    lovelace = hass.data.get("lovelace")
    if lovelace is None or lovelace.resource_mode != "storage":
        return
    resources = lovelace.resources
    await resources.async_get_info()
    for item in resources.async_items():
        if item.get("url", "").split("?", 1)[0] == CARD_PATH:
            await resources.async_delete_item(item["id"])
