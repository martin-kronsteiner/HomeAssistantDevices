"""Verify that tray stop requests end analysis and status never stores credentials."""

import io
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


class TrayControlTests(unittest.TestCase):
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
