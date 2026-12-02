"""The Marketplace build must expose exactly one installable integration."""

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


PROJECT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "marketplace_builder", PROJECT / "tools" / "build_marketplace_repository.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class MarketplacePackageTests(unittest.TestCase):
    def test_root_layout_and_brand(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = builder.build(Path(temporary) / "repo")
            components = list((target / "custom_components").iterdir())
            self.assertEqual([p.name for p in components], ["audio_light_sync"])
            source = PROJECT / "custom_components" / "audio_light_sync"
            self.assertEqual((components[0] / "manifest.json").read_bytes(),
                             (source / "manifest.json").read_bytes())
            self.assertTrue((components[0] / "brand" / "icon.png").exists())
            self.assertTrue((components[0] / "frontend" / "audio-light-sync-card.js").exists())
            self.assertTrue((target / "docs" / "controls.de.md").exists())
            self.assertTrue((target / "docs" / "dashboard-card.de.md").exists())
            self.assertTrue((target / "docs" / "dashboard-card.en.md").exists())
            manifest = json.loads((components[0] / "manifest.json").read_text())
            self.assertEqual(manifest["domain"], "audio_light_sync")
            self.assertTrue(manifest["issue_tracker"])
            self.assertTrue(manifest["codeowners"])
            self.assertEqual(json.loads((target / "hacs.json").read_text())["name"],
                             "Audio Light Sync")
            self.assertFalse(any(target.rglob("__pycache__")))

    def test_public_package_links_to_its_own_repository(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = builder.build(Path(temporary) / "repo", "martin-kronsteiner/AudioLightSync")
            manifest = json.loads((target / "custom_components/audio_light_sync/manifest.json").read_text())
            self.assertEqual(manifest["issue_tracker"],
                             "https://github.com/martin-kronsteiner/AudioLightSync/issues")
