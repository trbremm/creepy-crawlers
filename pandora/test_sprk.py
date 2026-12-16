"""Exercise the local SPRK+ board without opening Bluetooth."""
import io
import json
from contextlib import nullcontext, redirect_stdout
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from pandora import sprk


class SprkTests(unittest.TestCase):
    def test_scan_and_selection(self):
        toy = SimpleNamespace(address="one", name="SK-A", toy_type=SimpleNamespace(display_name="Sphero SPRK+"))
        with patch("sphero.hardware.connected", side_effect=nullcontext) as connect, \
                patch("sphero.hardware.run_body") as run, redirect_stdout(io.StringIO()) as out:
            sprk.observe([toy], "")
            sprk.observe([toy], "two")
            sprk.observe([toy, toy], "one")
            connect.assert_not_called()
            sprk.observe([toy], "one")
            connect.assert_called_once_with(toy)
            run.assert_called_once()
            _, args, _, step = run.call_args.args
            self.assertEqual((args.mode, args.seconds, step), ("observe", 5, None))
        scan, missing, ambiguous, start, end = map(json.loads, out.getvalue().splitlines())
        self.assertEqual(scan["devices"][0]["address"], "one")
        self.assertIn("error", missing)
        self.assertIn("error", ambiguous)
        self.assertEqual(start["mode"], "observe")
        self.assertEqual(end["event"], "finished")

    def test_no_control_options(self):
        for body in ({"address": "one", "arm": True}, {"address": ""}, {"mode": "pulse"}, []):
            self.assertEqual(sprk.respond(SimpleNamespace(send_error=int), body), 400)
