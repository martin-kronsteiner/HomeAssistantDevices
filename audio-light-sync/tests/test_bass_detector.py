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


if __name__ == "__main__":
    unittest.main()
