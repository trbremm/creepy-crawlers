"""Fast checks of the kraken route: Mendel's reader, the plan's open lines, the judge on the saved result.
The live run itself (3 min) is `python -m pandora grow "...kraken..." --out DIR`; it is not repeated here."""
import json
import unittest

from mendel import kraken as M
from pandora import kraken as K


class Kraken(unittest.TestCase):
    def setUp(self):
        self.g = json.loads((K.ROOT/"kraken/genome.json").read_text(encoding="utf-8"))

    def test_mendel_reads_and_refuses(self):
        M.read(self.g)
        for path, value in (("funnel.sign", -1), ("grip.fetch", "fist"), ("beat.note", "x => go()"), ("jet.newtons", 500)):
            with self.assertRaises(ValueError, msg=path):
                M.vary(self.g, path, value)
        self.assertEqual(M.vary(self.g, "grip.fetch", "coil")["grip"]["fetch"], "coil")
        self.assertIn("every 16 ticks", M.say_back(self.g))

    def test_grown_ring_regrows(self):
        self.assertTrue(M.regrow(self.g)["same"])

    def test_route_matches_only_cephalopods(self):
        self.assertTrue(K.matches("let's call it the kraken"))
        self.assertFalse(K.matches("grow a walking humanoid"))

    def test_open_lines_put_failed_tests_first(self):
        ok = {k: True for k in K.TEST}
        self.assertEqual(K.open_lines(ok)[0], "/kraken/turn-true")
        self.assertEqual(K.open_lines(dict(ok, fetch=False))[0], "/kraken/fetch")
        self.assertEqual(K.open_lines(dict(ok, eats=False))[0], "/kraken/approach")

    def test_judge_on_saved_result(self):
        r = json.loads((K.ROOT/"kraken/results/first.json").read_text(encoding="utf-8"))
        v = K.judge(r["summary"], r["hive_modules_loaded"])
        self.assertTrue(v["turn-true"] and v["steer-needed"] and v["disconnected"] and v["eats"])


if __name__ == "__main__":
    unittest.main()
