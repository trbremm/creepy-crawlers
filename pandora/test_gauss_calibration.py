import io
import unittest

from .gauss_calibration import ROOT, LAYOUTS, SEEDS, assess, cases, gauss, json
from .gauss_csv import load_pairs, analyze


class Calibration(unittest.TestCase):
    def test_closed(self):
        with self.assertRaises(ValueError):
            gauss.grow(dict(gauss.calibrated(11), reference_sites=[1, 2, 3]))

    def test_layouts(self):
        worlds = cases(81001, 160, True)
        for seed in SEEDS:
            pupil = json.loads((ROOT/f"gauss/calibrated/pupil-{seed}.json").read_bytes())
            args = pupil["gene"], pupil["state"], worlds
            live = assess(*args)
            self.assertEqual(live["correct"], [160]*len(LAYOUTS))
            self.assertEqual(live["useful"], [160]*len(LAYOUTS))
            self.assertEqual(assess(*args, stale=True)["correct"], [160,80,80,40,40,80])

    def test_csv(self):
        with (ROOT/"gauss/example.csv").open() as f:
            result = analyze(load_pairs(f))
        self.assertEqual(result["report"], "seed")
        self.assertAlmostEqual(result["fine_sd"], .8562026205315247)
        self.assertAlmostEqual(abs(result["fine_minus_coarse"]), .08507384871660638)
        result = analyze([(2**45+x, 2**45+x+1) for x in range(4)])
        self.assertEqual(result["paired_bootstrap_95"]["fine_minus_coarse"], [1, 1])
        self.assertEqual(result["report"], "both")

    def test_bad_rows(self):
        for line in ["a,1,2,3", "b,2,2,3", "b,1,nan,3", "b,1,1"]:
            with self.assertRaises(ValueError):
                load_pairs(io.StringIO("seed,duration,coarse,fine\na,1,1,2\n"+line))
