"""Validate token-free client settings and shutdown state without Windows audio."""

from pathlib import Path
import sys
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "companion"))
from live import StateWorker  # noqa: E402
from webhook_client import parse_response, validate_webhook_url  # noqa: E402


def response():
    return {"protocol": 1, "enabled": True, "settings_version": 3,
            "analysis": {"noise_milli": 3, "peak_milli": 12,
                         "trigger_percent": 55, "release_percent": 25,
                         "agc_seconds": 1.5, "pulse_hold_seconds": 0.30}}


class FakeClient:
    def __init__(self):
        self.messages = []

    def post(self, payload):
        self.messages.append(payload)
        return parse_response(response())


class WebhookClientTests(unittest.TestCase):
    def test_scoped_https_url_only(self):
        good = "https://homeassistant.home.arpa:8443/api/webhook/" + "a" * 64
        self.assertEqual(validate_webhook_url(good), good)
        for bad in (good.replace("https", "http", 1), good + "?secret=x",
                    good.replace("/api/webhook/", "/api/states/"),
                    good.replace("homeassistant", "user:pass@homeassistant")):
            with self.assertRaises(ValueError):
                validate_webhook_url(bad)

    def test_settings_are_complete_and_finite(self):
        enabled, version, settings = parse_response(response())
        self.assertTrue(enabled)
        self.assertEqual(version, 3)
        self.assertEqual(settings.min_peak, 0.012)
        bad = response()
        bad["analysis"]["trigger_percent"] = float("nan")
        with self.assertRaises(ValueError):
            parse_response(bad)

    def test_shutdown_sends_rest_instead_of_queued_pulse(self):
        client = FakeClient()
        worker = StateWorker(client)
        worker.start()
        try:
            deadline = time.monotonic() + 1
            while not worker.snapshot()[0] and time.monotonic() < deadline:
                time.sleep(0.01)
            self.assertTrue(worker.snapshot()[0])
            worker.submit("pulse")
            deadline = time.monotonic() + 1
            while not any(m.get("state") == "pulse" for m in client.messages) and time.monotonic() < deadline:
                time.sleep(0.01)
            self.assertTrue(any(m.get("state") == "pulse" for m in client.messages))
        finally:
            worker.stop()
        self.assertFalse(worker.thread.is_alive())
        self.assertEqual(client.messages[-1].get("state"), "rest")


if __name__ == "__main__":
    unittest.main()
