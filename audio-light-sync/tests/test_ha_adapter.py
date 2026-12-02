"""Exercise the bridge without installing Home Assistant in the test host."""

import asyncio
import importlib.util
import json
from pathlib import Path
import sys
import types
import unittest


def load_bridge():
    ha = types.ModuleType("homeassistant")
    ha.__path__ = []
    components = types.ModuleType("homeassistant.components")
    components.__path__ = []
    webhook = types.ModuleType("homeassistant.components.webhook")
    webhook.async_register = lambda *a, **k: None
    webhook.async_unregister = lambda *a, **k: None
    frontend = types.ModuleType("homeassistant.components.frontend")
    frontend.add_extra_js_url = lambda *a, **k: None
    frontend.remove_extra_js_url = lambda *a, **k: None
    http = types.ModuleType("homeassistant.components.http")
    http.StaticPathConfig = lambda *a, **k: (a, k)
    const = types.ModuleType("homeassistant.const")
    const.Platform = types.SimpleNamespace(NUMBER="number", SWITCH="switch")
    exceptions = types.ModuleType("homeassistant.exceptions")
    exceptions.HomeAssistantError = type("HomeAssistantError", (Exception,), {})
    for name, module in (
        ("homeassistant", ha), ("homeassistant.components", components),
        ("homeassistant.components.webhook", webhook),
        ("homeassistant.components.frontend", frontend),
        ("homeassistant.components.http", http),
        ("homeassistant.const", const),
        ("homeassistant.exceptions", exceptions),
    ):
        sys.modules[name] = module
    root = Path(__file__).resolve().parents[1] / "custom_components" / "audio_light_sync"
    spec = importlib.util.spec_from_file_location(
        "audio_light_sync", root / "__init__.py",
        submodule_search_locations=[str(root)],
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


bridge = load_bridge()


class FakeHass:
    def __init__(self):
        self.calls = []
        self.services = self
        self.config_entries = self

    async def async_call(self, domain, service, data, blocking=False):
        self.calls.append((domain, service, data, blocking))

    def async_update_entry(self, entry, *, options):
        entry.options = options


class FakeBody:
    def __init__(self, value):
        self.value = value

    async def read(self, maximum):
        return self.value[:maximum]


class FakeRequest:
    content_type = "application/json"

    def __init__(self, data):
        self.content = FakeBody(json.dumps(data).encode())


def report(sequence, state):
    return {"protocol": 1, "kind": "state", "session": "a" * 32,
            "sequence": sequence, "state": state}


class BridgeTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.hass = FakeHass()
        self.entry = types.SimpleNamespace(
            data={"light_entity": "light.test_ring"}, options={})
        self.runtime = bridge.AudioLightSyncRuntime(self.hass, self.entry)
        await self.runtime.set_value("enabled", True)

    async def asyncTearDown(self):
        await self.runtime.close()

    async def test_pulse_then_rest_drives_only_selected_light(self):
        response = await self.runtime.handle(None, None,
                                             FakeRequest(report(1, "pulse")))
        self.assertEqual(response.status, 200)
        data = json.loads(response.body)
        self.assertTrue(data["enabled"])
        self.assertEqual(data["analysis"]["peak_milli"], 12)
        await self.runtime.sender_task
        self.assertEqual(self.hass.calls[0][2], {
            "entity_id": "light.test_ring", "hs_color": [0, 100],
            "brightness_pct": 100,
        })

        response = await self.runtime.handle(None, None,
                                             FakeRequest(report(2, "rest")))
        self.assertEqual(response.status, 200)
        await self.runtime.sender_task
        self.assertEqual(self.hass.calls[-1][2], {
            "entity_id": "light.test_ring", "hs_color": [240, 100],
            "brightness_pct": 10,
        })

    async def test_first_poll_restores_rest_after_ha_restart(self):
        poll = {"protocol": 1, "kind": "poll", "session": "a" * 32,
                "sequence": 0}
        response = await self.runtime.handle(None, None, FakeRequest(poll))
        self.assertEqual(response.status, 200)
        await self.runtime.sender_task
        self.assertEqual(self.hass.calls[-1][2]["brightness_pct"], 10)

    async def test_bad_request_does_not_drive_light(self):
        result = await self.runtime.handle(None, None,
                                           FakeRequest(report(1, "yellow")))
        self.assertEqual(result.status, 400)
        self.assertEqual(self.hass.calls, [])
        result = await self.runtime.handle(None, None,
                                           FakeRequest({"bad": "x" * 2000}))
        self.assertEqual(result.status, 413)
        self.assertEqual(self.hass.calls, [])

    async def test_invalid_threshold_change_is_not_persisted(self):
        with self.assertRaises(Exception):
            await self.runtime.set_value("release_percent", 75)
        self.assertNotIn("release_percent", self.entry.options)


if __name__ == "__main__":
    unittest.main()
