"""Test the future HA receiver's independent protocol state machine."""

import importlib.util
from pathlib import Path
import sys
import unittest


MODULE = (Path(__file__).resolve().parents[1] / "custom_components"
          / "audio_light_sync" / "protocol.py")
spec = importlib.util.spec_from_file_location("receiver_protocol", MODULE)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)

Controls = module.Controls
Receiver = module.Receiver
ProtocolError = module.ProtocolError


def controls(enabled=True):
    return Controls(enabled, 7, dict(noise_milli=3, peak_milli=12,
                                     trigger_percent=55, release_percent=25,
                                     agc_seconds=1.5, pulse_hold_seconds=0.3))


def request(sequence, state=None, session="a" * 32):
    message = dict(protocol=1, kind="state" if state else "poll",
                   session=session, sequence=sequence)
    if state:
        message["state"] = state
    return message


class ReceiverTests(unittest.TestCase):
    def test_pulse_poll_rest_and_settings(self):
        receiver = Receiver()
        reply, action = receiver.receive(request(1), 0, controls())
        self.assertIsNone(action)
        self.assertEqual(reply["analysis"]["trigger_percent"], 55)
        self.assertEqual(receiver.receive(request(2, "pulse"), 0.1, controls())[1],
                         "pulse")
        self.assertIsNone(receiver.receive(request(3), 0.2, controls())[1])
        self.assertEqual(receiver.receive(request(4, "rest"), 0.3, controls())[1],
                         "rest")

    def test_expiry_and_disable_restore_rest(self):
        receiver = Receiver()
        receiver.receive(request(1, "pulse"), 0, controls())
        self.assertIsNone(receiver.expire(2.9))
        self.assertEqual(receiver.expire(3.0), "rest")
        self.assertIsNone(receiver.expire(4.0))
        self.assertIsNone(receiver.receive(request(2, "pulse"), 4.1,
                                           controls(False))[1])
        self.assertFalse(receiver.receive(request(3), 4.2, controls(False))[0]["enabled"])

    def test_new_session_retires_old_session(self):
        receiver = Receiver()
        receiver.receive(request(1, "pulse"), 0, controls())
        receiver.receive(request(0, session="b" * 32), 0.1, controls())
        self.assertEqual(receiver.state, "rest")
        with self.assertRaises(ProtocolError):
            receiver.receive(request(2, "pulse"), 0.2, controls())

    def test_malformed_and_replay_do_not_change_state(self):
        receiver = Receiver()
        receiver.receive(request(1, "pulse"), 0, controls())
        bad = [request(1), request(True),
               {**request(2), "kind": "state", "state": "yellow"},
               {**request(2), "protocol": True},
               {**request(2), "extra": "light.turn_off"}]
        for message in bad:
            with self.assertRaises(ProtocolError):
                receiver.receive(message, 0.1, controls())
            self.assertEqual(receiver.state, "pulse")

    def test_invalid_controls(self):
        with self.assertRaises(ValueError):
            Controls(True, 1, dict(noise_milli=12, peak_milli=3,
                                   trigger_percent=55, release_percent=25,
                                   agc_seconds=1.5, pulse_hold_seconds=0.3))


if __name__ == "__main__":
    unittest.main()
