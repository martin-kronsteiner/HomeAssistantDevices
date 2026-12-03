"""Protect existing dashboard resources when the integration adds its card."""

import types
import unittest

from test_ha_adapter import bridge


class Resources:
    def __init__(self):
        self.loaded = False
        self.items = [{"id": "other", "url": "/local/other-card.js", "res_type": "module"}]

    async def async_get_info(self):
        self.loaded = True

    def async_items(self):
        if not self.loaded:
            raise AssertionError("Existing dashboard resources were not loaded")
        return list(self.items)

    async def async_create_item(self, item):
        self.items.append({"id": "als", **item})

    async def async_update_item(self, item_id, values):
        next(item for item in self.items if item["id"] == item_id).update(values)

    async def async_delete_item(self, item_id):
        self.items = [item for item in self.items if item["id"] != item_id]


class Http:
    def __init__(self):
        self.paths = []

    async def async_register_static_paths(self, paths):
        self.paths.extend(paths)


class CardRegistrationTests(unittest.IsolatedAsyncioTestCase):
    async def test_register_once_and_remove_only_own_resource(self):
        from audio_light_sync.frontend import async_register_card, async_remove_card

        resources = Resources()
        hass = types.SimpleNamespace(
            http=Http(), data={"lovelace": types.SimpleNamespace(
                resource_mode="storage", resources=resources)})
        await async_register_card(hass)
        await async_register_card(hass)
        self.assertEqual(len(hass.http.paths), 1)
        self.assertEqual([item["id"] for item in resources.items], ["other", "als"])
        self.assertIn("?v=0.1.7", resources.items[-1]["url"])
        await async_remove_card(hass)
        self.assertEqual([item["id"] for item in resources.items], ["other"])


if __name__ == "__main__":
    unittest.main()
