"""Exercise the offline installer against an isolated HA config directory."""

from __future__ import annotations

import os
import subprocess
import struct
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
BUILDER = PROJECT / "tools" / "build_ha_installer.py"


class InstallerTest(unittest.TestCase):
    def test_fresh_install_and_upgrade_keep_existing_data(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            installer = root / "install.sh"
            subprocess.run(["python3", str(BUILDER), "--output", str(installer)], check=True, capture_output=True)
            config = root / "config"
            config.mkdir()
            env = {**os.environ, "ALS_CONFIG_DIR": str(config)}

            first = subprocess.run(["sh", str(installer)], env=env, text=True, capture_output=True)
            self.assertEqual(first.returncode, 0, first.stderr)
            target = config / "custom_components" / "audio_light_sync"
            self.assertTrue((target / "translations" / "de.json").exists())
            self.assertTrue((target / "icons.json").exists())
            self.assertTrue((target / "frontend" / "audio-light-sync-card.js").exists())
            for name, pixels in (("icon.png", 256), ("icon@2x.png", 512)):
                png = (target / "brand" / name).read_bytes()
                self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
                self.assertEqual(struct.unpack(">II", png[16:24]), (pixels, pixels))
            self.assertFalse((target / "__pycache__").exists())

            (target / "old_version_file").write_text("old version", encoding="utf-8")
            storage = config / ".storage" / "core.config_entries"
            storage.parent.mkdir()
            storage.write_text("existing pairings", encoding="utf-8")
            second = subprocess.run(["sh", str(installer)], env=env, text=True, capture_output=True)
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertFalse((target / "old_version_file").exists())
            backups = list((config / "audio_light_sync_backups").glob("audio_light_sync-*"))
            self.assertEqual(len(backups), 1)
            self.assertEqual((backups[0] / "old_version_file").read_text(), "old version")
            self.assertEqual(storage.read_text(), "existing pairings")

            damaged = root / "damaged.sh"
            damaged.write_bytes(installer.read_bytes().replace(b"__AUDIO_LIGHT_SYNC_PAYLOAD__\n", b"__AUDIO_LIGHT_SYNC_PAYLOAD__\nA", 1))
            failed = subprocess.run(["sh", str(damaged)], env=env, text=True, capture_output=True)
            self.assertNotEqual(failed.returncode, 0)
            self.assertTrue((target / "manifest.json").exists())
            self.assertEqual(len(list((config / "audio_light_sync_backups").iterdir())), 1)


if __name__ == "__main__":
    unittest.main()
