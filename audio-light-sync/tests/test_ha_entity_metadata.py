"""Check that each published setting has both language labels and an icon."""

import importlib.util
import json
from pathlib import Path
import unittest


ROOT = (Path(__file__).resolve().parents[1] /
        "custom_components" / "audio_light_sync")


def load_json(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


class EntityMetadataTests(unittest.TestCase):
    def test_entity_keys_match_in_both_languages_and_icons(self):
        spec = importlib.util.spec_from_file_location("als_const", ROOT / "const.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        expected = set(module.NUMBER_SETTINGS)
        for path in ("strings.json", "translations/en.json", "translations/de.json"):
            metadata = load_json(path)
            self.assertEqual(set(metadata["entity"]["number"]), expected, path)
            self.assertEqual(set(metadata["entity"]["switch"]), {"enabled"}, path)
            self.assertTrue(metadata["device"]["audio_light_sync"]["name"])
            for setting in metadata["entity"]["number"].values():
                self.assertTrue(setting["name"])
        icons = load_json("icons.json")["entity"]
        self.assertEqual(set(icons["number"]), expected)
        self.assertEqual(set(icons["switch"]), {"enabled"})
        for icon in icons["number"].values():
            self.assertTrue(icon["default"].startswith("mdi:"))


if __name__ == "__main__":
    unittest.main()
