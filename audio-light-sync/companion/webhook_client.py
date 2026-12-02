"""Scoped HTTPS webhook transport; never uses a Home Assistant user token."""

import json
import math
import re
import ssl
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from bass_detector import PulseSettings


WEBHOOK_PATH = re.compile(r"/api/webhook/[0-9a-f]{64}\Z")


def validate_webhook_url(url: str) -> str:
    """Accept only a complete HTTPS URL to a generated HA webhook ID."""
    if not isinstance(url, str):
        raise ValueError("Webhook URL must be a string")
    parts = urlsplit(url.strip())
    if (parts.scheme != "https" or not parts.hostname or parts.username
            or parts.password or parts.query or parts.fragment
            or not WEBHOOK_PATH.fullmatch(parts.path)):
        raise ValueError("Expected an HTTPS /api/webhook/<64-hex-ID> URL")
    try:
        _ = parts.port
    except ValueError as exc:
        raise ValueError("Invalid HTTPS port") from exc
    return url.strip()


def parse_response(payload):
    """Validate one complete HA settings response before replacing live values."""
    if not isinstance(payload, dict) or type(payload.get("protocol")) is not int:
        raise ValueError("Invalid response protocol")
    if payload["protocol"] != 1 or type(payload.get("enabled")) is not bool:
        raise ValueError("Invalid response flags")
    version = payload.get("settings_version")
    if type(version) is not int or version < 0:
        raise ValueError("Invalid settings version")
    analysis = payload.get("analysis")
    if not isinstance(analysis, dict) or set(analysis) != {
        "noise_milli", "peak_milli", "trigger_percent", "release_percent",
        "agc_seconds", "pulse_hold_seconds",
    }:
        raise ValueError("Missing or extra analysis settings")
    if any(type(value) not in (int, float) or not math.isfinite(value)
           for value in analysis.values()):
        raise ValueError("Analysis settings must be finite numbers")
    settings = PulseSettings.from_ha_controls(
        analysis,
        agc_seconds=analysis["agc_seconds"],
        pulse_hold_seconds=analysis["pulse_hold_seconds"],
    )
    return payload["enabled"], version, settings


class WebhookClient:
    def __init__(self, url: str, *, legacy_ca: bool = False):
        self.url = validate_webhook_url(url)
        self.context = ssl.create_default_context()
        if legacy_ca:
            # Only relax OpenSSL's strict X.509 mode for older private CAs.
            # Trust-chain and hostname verification remain enabled.
            self.context.verify_flags &= ~ssl.VERIFY_X509_STRICT

    def post(self, payload):
        data = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        request = Request(self.url, data=data, method="POST",
                          headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=3, context=self.context) as response:
            if response.status != 200:
                raise ValueError(f"Webhook returned HTTP {response.status}")
            body = response.read(2049)
        if len(body) > 2048:
            raise ValueError("Webhook response is too large")
        return parse_response(json.loads(body))
