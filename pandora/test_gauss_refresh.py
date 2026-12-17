import json
import unittest

from .gauss_refresh import ROOT, LAYOUTS, SEEDS, assess, bench, gauss, run


class Refresh(unittest.TestCase):
    def test_closed(self):
        with self.assertRaises(ValueError):
            gauss.grow(dict(gauss.refresh(11), first_action=1))
        with self.assertRaises(ValueError):
            gauss.grow(dict(gauss.refresh(11), reader=gauss.calibrated(29)))

    def test_restart(self):
        trials = bench(91001, True)[:24]
        full = run(11, trials, teach=True)
        half = run(11, trials[:12], teach=True)
        tail = run(11, trials[12:], saved=half["state"], teach=True)
        self.assertEqual(full["state"], tail["state"])
        self.assertEqual(full["rows"][12:], tail["rows"])
        self.assertNotEqual(half["state"]["weights"], tail["state"]["weights"])

    def test_hidden_swap(self):
        trials = bench(91001, True)[:36]
        for seed in SEEDS:
            pupil = json.loads((ROOT/f"gauss/refresh/pupil-{seed}.json").read_bytes())
            result = run(seed, trials, saved=pupil["state"])
            self.assertEqual(result["state"]["weights"], pupil["state"]["weights"])
            same = {}
            for (_, old, new), row in zip(trials, result["rows"], strict=True):
                key = (old[0], new[0])
                self.assertEqual(row["field"], [2-key[0], 2-key[1]])
                self.assertEqual(row["buy"], same.setdefault(key, row["buy"]))
                self.assertEqual(row["buy"], row["loads"].index(max(row["loads"])))
            self.assertEqual(len(same), 9)

    def test_cost(self):
        # Correct decisions with two unknown readings and no calibration.
        trials = [(dict(target=0), LAYOUTS[0], new) for new in LAYOUTS]
        rows = [dict(path=[0, 1], report=0, buy=0)]*6
        self.assertEqual(assess(trials, rows, cached=True)["net25"], .88)
        self.assertEqual(assess(trials, rows)["net25"], .82)
