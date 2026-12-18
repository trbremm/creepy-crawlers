"""Cross the paper boundary independently of the website."""
import json
import unittest
from .escher_paper import ROOT, SEEDS, escher, perform, session

HOME = ROOT/"escher/paper"


def read(seed,kind):
    return json.loads((HOME/f"{seed}-{kind}.json").read_text())


class Paper(unittest.TestCase):
    def test_return_to_origin(self):
        for seed in SEEDS:
            memory = read(seed,"memory")
            board = escher.grow(memory["gene"])
            jobs = [dict(saved=memory["pen"],cue=0,cut=cut)
                    for cut in ({},{"dry":True},{"split":True})]
            live, dry, split = perform(board,jobs)
            self.assertEqual(live,read(seed,"paper")["live"][0])
            self.assertEqual([t["action"] for t in live["trace"]], [1]*3+[2]*3+[3]*3+[4]*3+[0])
            self.assertEqual(live["trace"][-1]["tip"],0)
            self.assertEqual(live["trace"][0],dry["trace"][0])
            self.assertNotEqual(dry["trace"],live["trace"])
            # The tonic input survives the sensory seam. Check the
            # constant drive directly instead of assuming no movement.
            self.assertEqual(split["end"],"edge")
            self.assertEqual([t["action"] for t in split["trace"]],[1]*4)
            self.assertTrue(all(t["loads"]==split["trace"][0]["loads"] for t in split["trace"]))
            # Show only the endpoint paper or the original blank sheet,
            # same tip and cue, with no preceding motor actions.
            views = []
            for value in (0,.4):
                view = [value*v for v in live["paper"]]
                view[0] = view[20] = 1
                views.append(view)
            result, severed = session(board,[dict(saved=memory["pen"],probes=views,cut=c)
                                             for c in ({},{"split":True})])
            self.assertFalse(any(severed["trace"]["field"]))
            self.assertEqual(severed["tests"],[1,1])
            self.assertEqual(result["tests"],[1,0])

    def test_collision(self):
        for seed in SEEDS:
            trials = read(seed,"vision")
            a,b = [next(t for t in trials if (t["label"],t["cell"])==key)
                   for key in [(1,1),(3,2)]]
            self.assertEqual(a["pixels"],b["pixels"])
            self.assertEqual(a["guess"],b["guess"])
            self.assertIsNone(a["nearest"])
            self.assertEqual(len({tuple(t["pixels"]) for t in trials}),66)
