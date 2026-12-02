"""A white-only or missing light must not be offered as a pulse target."""

import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest


FILE = Path(__file__).resolve().parents[1] / "custom_components/audio_light_sync/device_selection.py"
spec = importlib.util.spec_from_file_location("device_selection", FILE)
selection = importlib.util.module_from_spec(spec)
spec.loader.exec_module(selection)


class DeviceSelectionTests(unittest.TestCase):
    def test_accepts_color_modes_and_rejects_white_or_absent(self):
        for modes in (["hs"], ["xy"], ["rgb"], ["rgbw"], ["rgbww"]):
            self.assertTrue(selection.supports_color(SimpleNamespace(
                attributes={"supported_color_modes": modes})))
        for modes in ([], ["onoff"], ["brightness"], ["color_temp"]):
            self.assertFalse(selection.supports_color(SimpleNamespace(
                attributes={"supported_color_modes": modes})))
        self.assertFalse(selection.supports_color(None))
