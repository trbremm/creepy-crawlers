import unittest

from .pressure import run


class Pressure(unittest.TestCase):
    def test_isolation_and_release(self):
        result = run()
        self.assertTrue(all(result[k] for k in ("polarity", "restart", "disconnected")))
        self.assertEqual(result["silent"]["insulated"], 0)
        self.assertGreater(result["silent"]["leak"], 0)
        rows = {r["delay"]: r for r in result["sweep"]}
        self.assertTrue(all(r["clamped"] == 0 for r in rows.values()))
        self.assertLess(rows[2]["near"], rows[2]["far"])
        self.assertGreater(rows[16]["near"], 0)
        for k in ("far", "constant", "shifted", "reset"):
            self.assertLess(rows[16][k], 0)
        for row in result["trace"]:
            self.assertAlmostEqual(sum(row[6:11]), 5)

    def test_cut(self):
        for args in (dict(mobility=0), dict(swelling=0)):
            self.assertTrue(all(r["near"] == r["far"] == 0 for r in run(**args)["sweep"]))
