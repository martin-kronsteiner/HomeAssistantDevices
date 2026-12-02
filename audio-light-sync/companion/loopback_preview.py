"""Preview binary bass pulses from a Windows playback device, without HA access.

Run from the audio-light-sync directory:
  py companion/loopback_preview.py --list-devices
  py companion/loopback_preview.py --duration 20
"""

import argparse
import math
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bass_detector import BassPulseDetector, PulseSettings  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list-devices", action="store_true")
    parser.add_argument("--speaker", help="output device name; default: Windows default")
    parser.add_argument("--duration", type=float, default=20,
                        help="preview seconds; 0 until Ctrl+C (default: 20)")
    parser.add_argument("--noise-milli", type=float, default=3)
    parser.add_argument("--peak-milli", type=float, default=12)
    parser.add_argument("--trigger-percent", type=float, default=55)
    parser.add_argument("--release-percent", type=float, default=25)
    parser.add_argument("--agc-seconds", type=float, default=1.5)
    parser.add_argument("--pulse-hold", type=float, default=0.30)
    args = parser.parse_args(argv)
    if not math.isfinite(args.duration) or args.duration < 0:
        parser.error("--duration must be finite and nonnegative")

    try:
        import soundcard as sc
    except ImportError:
        parser.exit(2, "Missing soundcard; install numpy and soundcard first.\n")
    if args.list_devices:
        for speaker in sc.all_speakers():
            print(speaker.name)
        return

    try:
        settings = PulseSettings.from_ha_controls(
            {"noise_milli": args.noise_milli, "peak_milli": args.peak_milli,
             "trigger_percent": args.trigger_percent,
             "release_percent": args.release_percent},
            agc_seconds=args.agc_seconds,
            pulse_hold_seconds=args.pulse_hold,
        )
    except ValueError as exc:
        parser.error(str(exc))

    speaker = sc.get_speaker(args.speaker) if args.speaker else sc.default_speaker()
    if speaker is None:
        parser.exit(2, "No playback device found.\n")
    loopback = sc.get_microphone(speaker.id, include_loopback=True)
    if loopback is None or not loopback.isloopback or loopback.channels < 2:
        parser.exit(2, "The selected output has no stereo WASAPI loopback.\n")

    rate = 48000
    frame_count = rate // 20
    detector = BassPulseDetector(settings)
    deadline = time.monotonic() + args.duration if args.duration else None
    print(f"Listening to {speaker.name}; no audio or events are sent anywhere.",
          flush=True)
    try:
        with loopback.recorder(samplerate=rate, channels=[0, 1],
                               blocksize=4800) as recorder:
            while deadline is None or time.monotonic() < deadline:
                samples = recorder.record(numframes=frame_count)
                now = time.monotonic()
                event = detector.process(samples, rate, now)
                if event is not None:
                    print(f"{event.upper()}  {now:.2f}", flush=True)
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        if detector.state == "pulse":
            print("REST  (preview ended)", flush=True)


if __name__ == "__main__":
    main()
