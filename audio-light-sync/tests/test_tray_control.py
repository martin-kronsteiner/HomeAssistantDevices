"""Verify that tray stop requests end analysis and status never stores credentials."""

import io
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "companion"))
from live import tray_status_writer, watch_stop_input  # noqa: E402

TRAY_FILE = Path(__file__).resolve().parents[1] / "companion" / "tray.pyw"
TRAY_LOADER = importlib.machinery.SourceFileLoader("audio_tray", str(TRAY_FILE))
TRAY_SPEC = importlib.util.spec_from_loader("audio_tray", TRAY_LOADER)
tray = importlib.util.module_from_spec(TRAY_SPEC)
TRAY_LOADER.exec_module(tray)


class TrayControlTests(unittest.TestCase):
    def test_bundled_autostart_needs_no_python_installation(self):
        with patch.object(tray.sys, "frozen", True, create=True), patch.object(
                tray.sys, "executable", r"C:\Apps\AudioLightSync.exe"):
            self.assertTrue(tray.startup_command().endswith('AudioLightSync.exe" --start'))
            self.assertIsNone(tray.legacy_command())

    def test_explicit_stop_or_closed_pipe_requests_shutdown(self):
        for contents in ("stop\n", ""):
            requested = threading.Event()
            with patch.object(sys, "stdin", io.StringIO(contents)):
                watch_stop_input(requested)
            self.assertTrue(requested.is_set())

    def test_status_contains_only_pid_and_state_and_is_removed(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.dict(os.environ, {"LOCALAPPDATA": directory}):
                (Path(directory) / "AudioLightSync").mkdir()
                write, remove = tray_status_writer()
                write("waiting")
                path = Path(directory) / "AudioLightSync" / "status.json"
                self.assertEqual(
                    json.loads(path.read_text(encoding="utf-8")),
                    {"pid": os.getpid(), "state": "waiting"},
                )
                write("active")
                self.assertEqual(
                    json.loads(path.read_text(encoding="utf-8"))["state"],
                    "active",
                )
                remove()
                self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
