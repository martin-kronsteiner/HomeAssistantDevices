"""Windows loopback -> local HA webhook, without a Home Assistant user token.

One-time pairing: py companion/live.py --pair [--legacy-ca]
Normal use:       py companion/live.py
"""

import argparse
import getpass
import json
import math
import os
from pathlib import Path
import secrets
import sys
import tempfile
import threading
import time
from urllib.error import HTTPError, URLError

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bass_detector import BassPulseDetector, PulseSettings  # noqa: E402
from webhook_client import WebhookClient, validate_webhook_url  # noqa: E402


POLL_INTERVAL = 2.0
STATE_GAP = 0.25


def acquire_single_instance():
    """Use a per-session Windows mutex so two companions cannot fight over HA."""
    if sys.platform != "win32":
        return None
    import ctypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    create = kernel32.CreateMutexW
    create.argtypes = (ctypes.c_void_p, ctypes.c_bool, ctypes.c_wchar_p)
    create.restype = ctypes.c_void_p
    close = kernel32.CloseHandle
    close.argtypes = (ctypes.c_void_p,)
    close.restype = ctypes.c_bool
    handle = create(None, False, "Local\\AudioLightSyncCompanion")
    if not handle:
        raise OSError(ctypes.get_last_error(), "Cannot create companion mutex")
    if ctypes.get_last_error() == 183:  # ERROR_ALREADY_EXISTS
        close(handle)
        raise RuntimeError("Audio Light Sync is already running in this session")
    return handle, close


def release_single_instance(mutex):
    if mutex is not None:
        handle, close = mutex
        close(handle)


def pairing_path():
    base = os.environ.get("LOCALAPPDATA")
    if not base:
        raise RuntimeError("LOCALAPPDATA is missing; this companion needs Windows")
    return Path(base) / "AudioLightSync" / "pairing.json"


def save_pairing(url, legacy_ca):
    path = pairing_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps({"version": 1,
                          "url": validate_webhook_url(url),
                          "legacy_ca": bool(legacy_ca)}).encode("utf-8")
    fd, temporary = tempfile.mkstemp(prefix=".pair-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
        os.chmod(temporary, 0o600)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def load_pairing():
    path = pairing_path()
    with path.open("r", encoding="utf-8") as stream:
        data = json.load(stream)
    if (type(data) is not dict or data.get("version") != 1
            or type(data.get("legacy_ca")) is not bool):
        raise ValueError("Invalid local pairing file")
    return validate_webhook_url(data["url"]), data["legacy_ca"]


class StateWorker:
    """Send the latest state on a separate thread; never backlog audio events."""

    def __init__(self, client, status_callback=None):
        self.client = client
        self.status_callback = status_callback
        self.condition = threading.Condition()
        self.enabled = False
        self.connected = False
        self.settings = PulseSettings()
        self.version = -1
        self.pending = None
        self.closing = False
        self.last_sent = None
        self.in_flight = None
        self.session = secrets.token_hex(16)
        self.sequence = 0
        self.thread = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self.thread.start()

    def snapshot(self):
        with self.condition:
            return self.enabled and self.connected, self.settings, self.version

    def submit(self, state):
        if state not in ("pulse", "rest"):
            raise ValueError("Invalid state")
        with self.condition:
            if not self.closing:
                # Compare with an active request when one is in flight: the
                # last acknowledged state is then no longer the next HA state.
                target = self.in_flight if self.in_flight is not None else self.last_sent
                self.pending = None if state == target else state
                self.condition.notify()

    def stop(self):
        with self.condition:
            self.closing = True
            # Never send a queued pulse as the final command.
            self.pending = "rest" if self.connected and self.enabled else None
            self.condition.notify()
        self.thread.join(timeout=3.5)

    def _run(self):
        last_state_at = float("-inf")
        next_poll = 0.0
        warned = False
        while True:
            with self.condition:
                now = time.monotonic()
                if self.pending is not None and self.pending == self.last_sent:
                    self.pending = None
                if self.closing and self.pending is None:
                    return
                can_send = self.pending is not None and now - last_state_at >= STATE_GAP
                if can_send:
                    state = self.pending
                    self.pending = None
                    kind = "state"
                    self.in_flight = state
                elif not self.closing and now >= next_poll:
                    state = None
                    kind = "poll"
                else:
                    wait = max(0.001, STATE_GAP - (now - last_state_at)) if self.pending else 10.0
                    if not self.closing:
                        wait = min(wait, max(0.001, next_poll - now))
                    self.condition.wait(timeout=wait)
                    continue
                message = {"protocol": 1, "kind": kind,
                           "session": self.session, "sequence": self.sequence}
                self.sequence += 1
                if state is not None:
                    message["state"] = state
            try:
                enabled, version, settings = self.client.post(message)
            except (HTTPError, URLError, OSError, ValueError, KeyError) as exc:
                with self.condition:
                    self.enabled = False
                    self.connected = False
                    self.pending = None
                    self.last_sent = None
                    self.in_flight = None
                    self.session = secrets.token_hex(16)
                    self.sequence = 0
                    next_poll = time.monotonic() + POLL_INTERVAL
                    if self.closing:
                        return
                if not warned:
                    print(f"HA connection or settings unavailable: {exc}", flush=True)
                    warned = True
                if self.status_callback:
                    self.status_callback("offline")
                continue
            with self.condition:
                self.enabled = enabled
                self.connected = True
                if not enabled:
                    self.pending = None
                if version != self.version:
                    self.settings = settings
                    self.version = version
                    print(f"HA settings version {version} applied.", flush=True)
                if kind == "state":
                    last_state_at = time.monotonic()
                    self.in_flight = None
                    self.last_sent = state if enabled else None
                    if enabled:
                        print(f"Ring {state.upper()}", flush=True)
                next_poll = time.monotonic() + POLL_INTERVAL
                if self.closing:
                    return
            if warned:
                print("HA connection restored.", flush=True)
                warned = False
            if self.status_callback:
                self.status_callback("active" if enabled else "waiting")


def watch_stop_input(stop_requested):
    """The tray owns stdin; a closed pipe also asks the companion to stop."""
    try:
        for line in sys.stdin:
            if line.strip() == "stop":
                break
    finally:
        stop_requested.set()


def tray_status_writer():
    """Expose only process/status metadata, never the paired webhook URL."""
    path = pairing_path().with_name("status.json")
    previous = None

    def write(state):
        nonlocal previous
        if state == previous:
            return
        payload = json.dumps({"pid": os.getpid(), "state": state})
        temporary = path.with_name(f"status-{os.getpid()}.tmp")
        try:
            temporary.write_text(payload, encoding="utf-8")
            os.replace(temporary, path)
            previous = state
        except OSError:
            pass

    def remove():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if data.get("pid") == os.getpid():
                path.unlink(missing_ok=True)
        except (OSError, ValueError):
            pass

    return write, remove


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pair", action="store_true", help="save one scoped webhook URL")
    parser.add_argument("--forget-pairing", action="store_true")
    parser.add_argument("--legacy-ca", action="store_true",
                        help="relax only strict X.509 mode for an older trusted local CA")
    parser.add_argument("--list-devices", action="store_true")
    parser.add_argument("--speaker", help="playback device; default: Windows default")
    parser.add_argument("--duration", type=float, default=0,
                        help="seconds; 0 means run until Ctrl+C")
    parser.add_argument("--control-stdin", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if not math.isfinite(args.duration) or args.duration < 0:
        parser.error("--duration must be finite and nonnegative")
    if args.pair and args.forget_pairing:
        parser.error("Choose --pair or --forget-pairing")
    if args.forget_pairing:
        pairing_path().unlink(missing_ok=True)
        print("Local pairing removed.")
        return
    if args.pair:
        url = getpass.getpass("Local HA webhook URL (hidden): ").strip()
        client = WebhookClient(url, legacy_ca=args.legacy_ca)
        client.post({"protocol": 1, "kind": "poll",
                     "session": secrets.token_hex(16), "sequence": 0})
        save_pairing(url, args.legacy_ca)
        print("Paired. The scoped URL was saved for this Windows user.")
        return

    try:
        import soundcard as sc
    except ImportError:
        parser.exit(2, "Missing soundcard; install numpy and soundcard first.\n")
    if args.list_devices:
        for speaker in sc.all_speakers():
            print(speaker.name)
        return
    try:
        url, legacy_ca = load_pairing()
    except (OSError, KeyError, ValueError) as exc:
        parser.exit(2, f"Pairing unavailable: {exc}. Use --pair once.\n")
    client = WebhookClient(url, legacy_ca=legacy_ca)
    speaker = sc.get_speaker(args.speaker) if args.speaker else sc.default_speaker()
    if speaker is None:
        parser.exit(2, "No playback device found.\n")
    loopback = sc.get_microphone(speaker.id, include_loopback=True)
    if loopback is None or not loopback.isloopback or loopback.channels < 2:
        parser.exit(2, "The selected output has no stereo WASAPI loopback.\n")

    try:
        mutex = acquire_single_instance()
    except RuntimeError as exc:
        parser.exit(2, f"{exc}. Stop the existing process first.\n")
    stop_requested = threading.Event()
    write_status = remove_status = None
    if args.control_stdin:
        write_status, remove_status = tray_status_writer()
        write_status("starting")
        if sys.stdin is None:
            parser.exit(2, "Tray control pipe is unavailable.\n")
        threading.Thread(target=watch_stop_input, args=(stop_requested,),
                         daemon=True).start()
    worker = StateWorker(client, status_callback=write_status)
    deadline = time.monotonic() + args.duration if args.duration else None
    try:
        worker.start()
        print(f"Loopback: {speaker.name}; waiting for the HA Music sync switch.",
              flush=True)
        while not stop_requested.is_set() and (deadline is None or time.monotonic() < deadline):
            enabled, settings, version = worker.snapshot()
            if not enabled:
                stop_requested.wait(0.1)
                continue
            detector = BassPulseDetector(settings)
            current_version = version
            print("Music sync enabled in HA.", flush=True)
            with loopback.recorder(samplerate=48000, channels=[0, 1],
                                   blocksize=4800) as recorder:
                while not stop_requested.is_set() and (deadline is None or time.monotonic() < deadline):
                    enabled, settings, version = worker.snapshot()
                    if not enabled:
                        break
                    if version != current_version:
                        detector.set_settings(settings)
                        current_version = version
                    samples = recorder.record(numframes=48000 // 20)
                    event = detector.process(samples, 48000, time.monotonic())
                    if event is not None:
                        worker.submit(event)
            if deadline is not None and time.monotonic() >= deadline:
                print("Duration ended.", flush=True)
            else:
                print("Music sync paused by HA or connection loss.", flush=True)
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        if worker.thread.is_alive():
            worker.stop()
        if remove_status:
            remove_status()
        release_single_instance(mutex)


if __name__ == "__main__":
    main()
