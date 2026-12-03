"""Local bass detector. It has no Home Assistant or network dependency."""

from dataclasses import dataclass
from collections import deque
import math
from typing import Mapping

import numpy as np


@dataclass(frozen=True)
class PulseSettings:
    noise_floor: float = 0.003
    min_peak: float = 0.012
    on_ratio: float = 0.55
    off_ratio: float = 0.25
    agc_seconds: float = 1.5
    pulse_hold_seconds: float = 0.30

    def __post_init__(self):
        values = (self.noise_floor, self.min_peak, self.on_ratio,
                  self.off_ratio, self.agc_seconds, self.pulse_hold_seconds)
        if not all(math.isfinite(value) for value in values):
            raise ValueError("All pulse settings must be finite")
        if not (0 <= self.noise_floor < self.min_peak
                and 0 < self.off_ratio < self.on_ratio <= 1
                and self.agc_seconds > 0 and self.pulse_hold_seconds >= 0):
            raise ValueError("Invalid noise, peak, ratio, or timing settings")

    @classmethod
    def from_ha_controls(cls, values: Mapping[str, float], *,
                         agc_seconds: float = 1.5,
                         pulse_hold_seconds: float = 0.30):
        """Convert the current HA helper units (per mille and percent)."""
        return cls(
            noise_floor=float(values["noise_milli"]) / 1000,
            min_peak=float(values["peak_milli"]) / 1000,
            on_ratio=float(values["trigger_percent"]) / 100,
            off_ratio=float(values["release_percent"]) / 100,
            agc_seconds=agc_seconds,
            pulse_hold_seconds=pulse_hold_seconds,
        )


def _audio_levels(samples, sample_rate: int) -> tuple[float, float] | None:
    """Return bass and broadband RMS from one mono or multichannel window.

    Invalid, empty, or clipped input yields None and must not affect state.
    """
    if sample_rate <= 0:
        raise ValueError("sample_rate must be positive")
    audio = np.asarray(samples, dtype=np.float64)
    if audio.ndim == 1:
        mono = audio.copy()
    elif audio.ndim == 2 and audio.shape[1] > 0:
        mono = audio.mean(axis=1)
    else:
        return None
    if not mono.size or not np.isfinite(mono).all() or np.max(np.abs(mono)) > 1:
        return None
    mono -= mono.mean()
    broadband = float(np.sqrt(np.mean(mono ** 2)))
    spectrum = np.fft.rfft(mono * np.hanning(len(mono)))
    frequencies = np.fft.rfftfreq(len(mono), 1 / sample_rate)
    band = (frequencies >= 45) & (frequencies <= 180)
    bass = float(2 * np.sqrt(2 * np.sum(np.abs(spectrum[band]) ** 2)) / len(mono))
    return bass, broadband


def bass_rms(samples, sample_rate: int) -> float | None:
    """Return the unnormalized 45–180 Hz bass level for diagnostics."""
    levels = _audio_levels(samples, sample_rate)
    return levels[0] if levels is not None else None


class BassPulseDetector:
    """Normalize playback gain, then detect bass above its recent background."""

    # Normalize to the same broadband level whether loopback is captured before
    # or after the Windows endpoint volume control. No endpoint API or device
    # name is involved. The gain limit avoids amplifying nearly silent input.
    _TARGET_RMS = 0.06
    _MAX_GAIN = 32.0
    _VOLUME_WINDOW_SECONDS = 1.0
    _BACKGROUND_SECONDS = 1.0

    def __init__(self, settings: PulseSettings | None = None):
        self.settings = settings or PulseSettings()
        self.reference = 0.0
        self._volume_history = deque()
        self._background = deque()
        self.state = "rest"
        self._announced = False
        self._last_frame_at = None
        self._pulse_since = None

    def set_settings(self, settings: PulseSettings):
        if not isinstance(settings, PulseSettings):
            raise TypeError("settings must be PulseSettings")
        self.settings = settings

    def process(self, samples, sample_rate: int, now: float) -> str | None:
        """Return 'pulse' or 'rest' on a change (including the first valid frame)."""
        if not math.isfinite(now):
            raise ValueError("now must be finite")
        if self._last_frame_at is not None and now < self._last_frame_at:
            raise ValueError("now must be monotonic")
        levels = _audio_levels(samples, sample_rate)
        if levels is None:
            return None

        dt = 0.0 if self._last_frame_at is None else now - self._last_frame_at
        self._last_frame_at = now
        config = self.settings
        bass, broadband = levels
        self._volume_history.append((now, broadband))
        while self._volume_history[0][0] < now - self._VOLUME_WINDOW_SECONDS:
            self._volume_history.popleft()
        volume_reference = max(value for _, value in self._volume_history)
        gain = min(self._MAX_GAIN,
                   self._TARGET_RMS / max(volume_reference, 1e-12))
        level = bass * gain

        self._background.append((now, level))
        while self._background[0][0] < now - self._BACKGROUND_SECONDS:
            self._background.popleft()
        # A low percentile tracks the continuous bass under discrete beats.
        # Subtracting it also lets the release threshold work with bass-heavy
        # music, where the resting level is above 25% of the loudest beat.
        background = float(np.percentile(
            [value for _, value in self._background], 35)) if len(self._background) >= 5 else 0.0
        activity = max(0.0, level - background)
        self.reference = max(activity,
                             self.reference * math.exp(-dt / config.agc_seconds))
        trigger = (activity > config.noise_floor and activity >= config.min_peak
                   and activity >= config.on_ratio * self.reference)
        release = (activity <= config.noise_floor
                   or activity <= config.off_ratio * self.reference)

        if self.state == "rest" and trigger:
            self.state = "pulse"
            self._pulse_since = now
        elif (self.state == "pulse" and release
              and now - self._pulse_since >= config.pulse_hold_seconds):
            self.state = "rest"
            self._pulse_since = None

        if not self._announced or self.state != self._announced_state:
            self._announced = True
            self._announced_state = self.state
            return self.state
        return None
