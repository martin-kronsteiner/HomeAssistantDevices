"""Pure protocol core for a future Home Assistant webhook adapter.

No Home Assistant imports: validation and state behavior can be tested locally.
The adapter must authenticate by a unique local-only webhook ID, limit body size,
serialize requests, rate-limit light commands, and handle HA service failures.
"""

from dataclasses import dataclass
from collections import deque
import math
import re
from typing import Mapping


SESSION = re.compile(r"[0-9a-f]{32}\Z")
ANALYSIS_KEYS = (
    "noise_milli", "peak_milli", "trigger_percent", "release_percent",
    "agc_seconds", "pulse_hold_seconds",
)


@dataclass(frozen=True)
class Controls:
    enabled: bool
    settings_version: int
    analysis: Mapping[str, float]

    def __post_init__(self):
        if type(self.enabled) is not bool or type(self.settings_version) is not int:
            raise ValueError("Invalid enabled or version")
        if self.settings_version < 0 or set(self.analysis) != set(ANALYSIS_KEYS):
            raise ValueError("Invalid analysis keys or version")
        values = self.analysis
        if any(type(values[k]) not in (int, float) or not math.isfinite(values[k])
               for k in ANALYSIS_KEYS):
            raise ValueError("Analysis values must be finite numbers")
        if not (0 <= values["noise_milli"] < values["peak_milli"] <= 100
                and 0 < values["release_percent"] < values["trigger_percent"] <= 100
                and values["agc_seconds"] > 0
                and values["pulse_hold_seconds"] >= 0):
            raise ValueError("Invalid threshold or timing values")

    def response(self):
        return {"protocol": 1, "enabled": self.enabled,
                "settings_version": self.settings_version,
                "analysis": dict(self.analysis)}


class ProtocolError(ValueError):
    """Malformed request; the adapter should not drive a light."""


class Receiver:
    """Process poll/state requests; return the state to apply or None."""

    def __init__(self, timeout_seconds=3.0):
        if not math.isfinite(timeout_seconds) or timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")
        self.timeout_seconds = timeout_seconds
        self.session = None
        self.sequence = -1
        self.last_seen = None
        self.state = "rest"
        self.old_sessions = set()
        self._old_session_order = deque(maxlen=32)

    def receive(self, message, now: float, controls: Controls):
        """Return (response, light_state), with light_state on a transition.

        An old session cannot resume after a new boot session has been accepted.
        The adapter must serialize calls so this check and state update are atomic.
        """
        if not isinstance(message, dict) or set(message) not in (
            {"protocol", "kind", "session", "sequence"},
            {"protocol", "kind", "session", "sequence", "state"},
        ):
            raise ProtocolError("Invalid request fields")
        if type(message["protocol"]) is not int or message["protocol"] != 1:
            raise ProtocolError("Unsupported protocol")
        kind = message["kind"]
        if kind not in ("poll", "state") or ("state" in message) != (kind == "state"):
            raise ProtocolError("Invalid request kind")
        if kind == "state" and message["state"] not in ("pulse", "rest"):
            raise ProtocolError("Invalid state")
        session = message["session"]
        sequence = message["sequence"]
        if (type(session) is not str or SESSION.fullmatch(session) is None
                or type(sequence) is not int or not 0 <= sequence < 2**63):
            raise ProtocolError("Invalid session or sequence")
        if not math.isfinite(now) or (self.last_seen is not None and now < self.last_seen):
            raise ProtocolError("Invalid clock")
        if session in self.old_sessions:
            raise ProtocolError("Retired session")
        if session == self.session and sequence <= self.sequence:
            raise ProtocolError("Out-of-order request")

        previous = self.state
        if session != self.session:
            if self.session is not None:
                if len(self._old_session_order) == self._old_session_order.maxlen:
                    self.old_sessions.discard(self._old_session_order.popleft())
                self._old_session_order.append(self.session)
                self.old_sessions.add(self.session)
            self.session = session
            self.state = "rest"
        self.sequence = sequence
        self.last_seen = now
        if controls.enabled and kind == "state":
            self.state = message["state"]
        elif not controls.enabled:
            self.state = "rest"
        return controls.response(), self.state if self.state != previous else None

    def expire(self, now: float):
        """Return 'rest' once when the companion goes silent."""
        if not math.isfinite(now):
            raise ValueError("Invalid clock")
        if self.last_seen is None or now - self.last_seen < self.timeout_seconds:
            return None
        self.last_seen = None
        if self.state == "pulse":
            self.state = "rest"
            return "rest"
        return None

