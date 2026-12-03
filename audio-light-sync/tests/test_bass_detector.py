"""Run with: python -m unittest discover -s tests -v (from audio-light-sync)."""

import importlib.util
from pathlib import Path
import unittest

import numpy as np


MODULE = Path(__file__).resolve().parents[1] / "companion" / "bass_detector.py"
spec = importlib.util.spec_from_file_location("bass_detector", MODULE)
detector_module = importlib.util.module_from_spec(spec)
import sys
sys.modules[spec.name] = detector_module
spec.loader.exec_module(detector_module)

BassPulseDetector = detector_module.BassPulseDetector
PulseSettings = detector_module.PulseSettings
bass_rms = detector_module.bass_rms


class BassDetectorTests(unittest.TestCase):
    def setUp(self):
        self.rate = 48000
        self.time = np.arange(self.rate // 20) / self.rate
        self.bass = 0.1 * np.sin(2 * np.pi * 80 * self.time)
        self.treble = 0.1 * np.sin(2 * np.pi * 1000 * self.time)
        self.silence = np.zeros_like(self.bass)

    def test_pulse_holds_then_releases_and_does_not_repeat(self):
        detector = BassPulseDetector()
        self.assertEqual(detector.process(self.bass, self.rate, 0), "pulse")
        self.assertIsNone(detector.process(self.silence, self.rate, 0.1))
        self.assertEqual(detector.process(self.silence, self.rate, 0.35), "rest")
        self.assertIsNone(detector.process(self.silence, self.rate, 0.40))
        self.assertEqual(detector.process(self.bass, self.rate, 0.45), "pulse")

    def test_ignores_outside_band_and_invalid_frames(self):
        detector = BassPulseDetector()
        self.assertEqual(detector.process(self.treble, self.rate, 0), "rest")
        self.assertIsNone(detector.process(np.array([np.nan]), self.rate, 0.1))
        self.assertIsNone(detector.process(np.array([2.0]), self.rate, 0.2))
        self.assertEqual(detector.process(self.bass, self.rate, 0.3), "pulse")

    def test_stereo_and_ha_units(self):
        controls = dict(noise_milli=3, peak_milli=12,
                        trigger_percent=55, release_percent=25)
        settings = PulseSettings.from_ha_controls(controls)
        self.assertAlmostEqual(settings.noise_floor, 0.003)
        self.assertEqual(BassPulseDetector(settings).process(
            np.column_stack((self.bass, self.bass)), self.rate, 0), "pulse")
        self.assertGreater(bass_rms(self.bass, self.rate), 0.012)

    def test_invalid_thresholds_and_clock(self):
        with self.assertRaises(ValueError):
            PulseSettings(on_ratio=0.2, off_ratio=0.3)
        with self.assertRaises(ValueError):
            PulseSettings(noise_floor=float("nan"))
        detector = BassPulseDetector()
        detector.process(self.silence, self.rate, 1.0)
        with self.assertRaises(ValueError):
            detector.process(self.silence, self.rate, 0.9)

    def test_pulses_do_not_depend_on_playback_gain_or_output_name(self):
        # A continuous bass line with stronger beats is the case in which
        # the previous absolute gate lost quiet beats and held loud ones.
        def events(gain):
            detector = BassPulseDetector()
            transitions = []
            for frame in range(120):
                beat = frame % 12 < 4
                audio = gain * (
                    0.045 * np.sin(2 * np.pi * 90 * self.time)
                    + (0.10 if beat else 0) * np.sin(2 * np.pi * 78 * self.time)
                    + 0.06 * np.sin(2 * np.pi * 1000 * self.time))
                state = detector.process(audio, self.rate, frame * 0.05)
                if state is not None:
                    transitions.append((frame, state))
            return transitions

        reference = events(0.4)
        self.assertEqual(len([s for _, s in reference if s == "pulse"]), 10)
        self.assertEqual(len([s for _, s in reference if s == "rest"]), 10)
        for gain in (0.03, 0.1, 1.0):
            self.assertEqual(events(gain), reference)

    def test_silence_releases_even_after_loud_music(self):
        detector = BassPulseDetector()
        self.assertEqual(detector.process(self.bass, self.rate, 0), "pulse")
        for frame in range(1, 20):
            event = detector.process(self.silence, self.rate, frame * 0.05)
        self.assertEqual(detector.state, "rest")
        self.assertIsNone(event)
        self.assertEqual(detector.process(self.treble, self.rate, 1.05), None)

    def test_recovers_after_keyboard_volume_changes(self):
        detector = BassPulseDetector()
        events = []
        for frame in range(160):
            gain = 0.1 if frame < 50 else (1.0 if frame < 100 else 0.03)
            beat = frame % 12 < 4
            audio = gain * (
                0.045 * np.sin(2 * np.pi * 90 * self.time)
                + (0.10 if beat else 0) * np.sin(2 * np.pi * 78 * self.time)
                + 0.06 * np.sin(2 * np.pi * 1000 * self.time))
            state = detector.process(audio, self.rate, frame * 0.05)
            if state is not None:
                events.append((frame, state))
        for start, end in ((0, 50), (50, 100), (130, 160)):
            states = [state for frame, state in events if start <= frame < end]
            self.assertIn("pulse", states)
            self.assertIn("rest", states)


if __name__ == "__main__":
    unittest.main()
