import unittest
from . import artifacts
from .tensor_demo import nested
from .tensor_ir import decode, encode, loads, original


class WiringTests(unittest.TestCase):
    def test_roundtrip(self):
        for task, source in [("relay", original("relay")), ("fly", original("fly")),
                             ("relay", nested())]:
            rows = encode(task, source)
            spec = decode(task, rows)
            self.assertEqual(encode(task, spec), rows)
            artifacts.build(spec)

    def test_names_and_order(self):
        spec = original("relay")
        expected = encode("relay", spec)
        root = spec["modules"]["wire"]
        nodes = root["nodes"]
        nodes["renamed"] = nodes.pop("direct")
        root["outputs"]["second"]["source"] = "renamed.out"
        self.assertEqual(encode("relay", spec), expected)

    def test_reject(self):
        with self.assertRaises(ValueError):
            loads('{"delay":1,"delay":0}')
        for field, value in [(0, 2), (1, 1), (2, -1), (2, 1), (3, True), (3, 2)]:
            rows = encode("relay", original("relay"))
            rows[0][0][field] = value
            with self.assertRaises(ValueError):
                decode("relay", rows)
        for change in ("unused", "extra", "abi"):
            spec = original("relay")
            root = spec["modules"]["wire"]
            if change == "unused":
                root["nodes"]["dead"] = root["nodes"]["head"]
            elif change == "extra":
                root["nodes"]["head"]["extra"] = 0
            else:
                root["outputs"]["new"] = root["outputs"].pop("first")
            with self.assertRaises(ValueError):
                encode("relay", spec)

    def test_valid_edit_fails_replay(self):
        rows = encode("relay", nested())
        rows[1][0][3] = 0
        changed = decode("relay", rows)
        with self.assertRaisesRegex(ValueError, "extra_tick"):
            artifacts.build(changed)
