import json
import unittest

from .catalog import catalog, reply
from .freud import describe, inspect_check, monitor, observer
from .levels import levels
from .test_pandora import invoke


class Freud(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = catalog()

    def test_all_scenes(self):
        for i in range(8):
            bits = format(i, "03b")
            baseline = levels(self.entries, "check", bits)
            with monitor() as events:
                self.assertEqual(levels(self.entries, "check", bits), baseline)
            self.assertEqual(len(events), 6)
            for tick, (read, step) in enumerate(zip(events[:3], events[3:])):
                key = read["reader"]
                self.assertEqual((step["reader"], step["tick"]), (key, tick))
                u, v = baseline["case"][key]["read"]
                self.assertEqual([read["state"][k] for k in ("u", "v")], [u, v])
                if key != "reference":
                    self.assertEqual([int(x > 0) for x in read["logits"]], [u, v])
                self.assertEqual(step["slots"]["root/delta"], str(u - v))
                self.assertEqual(step["action"], baseline["volume_actions"][key])

    def test_scoped_screen(self):
        with monitor() as events:
            with self.assertRaises(ValueError):
                inspect_check(self.entries, "002")
            inspect_check(self.entries, "010")
            self.assertEqual(events, [])
            levels(self.entries, "check", "111", screen=True)
            self.assertEqual([e["reader"] for e in events], ["placed", "shared"] * 2)
        self.assertIsNone(observer.get())

    def test_chat_and_cli(self):
        text, choices = reply(self.entries, "freud check 010")
        self.assertEqual(choices, [])
        self.assertIn("different delta", text)
        result = invoke("freud", "check", "010", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(describe(json.loads(result.stdout)), text)
