"""Intervene on teaching alone, then replay unchanged artist wiring."""
import random
import unittest
from .escher_wings import ROOT, SEEDS, examples, escher, session, retina, worker
from .escher_branches import attach
from .check_escher_wings import audit, read

HOME=ROOT/"escher/wings"


class Wings(unittest.TestCase):
    def test_saved_controls(self):
        for seed in SEEDS:
            audit(HOME,seed)
            transfer=read(HOME,f"{seed}-confirmation")
            self.assertEqual((transfer["correct"],transfer["rule"]),(8,8))
            self.assertTrue(all(transfer["locality"]))
            trials=read(HOME,f"{seed}-feathers")
            self.assertEqual(len(trials),172)
            self.assertTrue(all(t["exact"]!=t["symmetric"] and t["combined"] for t in trials))
            self.assertEqual(sum(t["one"]==0 for t in trials),8)

    def test_reteach_routes(self):
        # The four fixed physical ports are unchanged. Only the examples
        # exchange destinations. All levels must obey the new convention.
        records=read(HOME,"cases")
        cases=[records[i] for i in (0,1,14,15,28,29)]
        frames=[c["frame"] for c in cases]
        for seed in SEEDS:
            spec=attach(HOME,seed)
            board=escher.grow(spec["gene"])
            rng=random.Random(seed)
            rows=examples()["route"]
            opposite=[0,2,1,4,3]
            lessons=[(retina(bits),opposite[y]) for _ in range(100)
                     for bits,y in rng.sample(rows,len(rows))]
            trained,=session(board,[dict(lessons=lessons)])
            untouched=dict(frames=frames,cut=dict(bridge=True))
            before,off=worker(spec,[untouched,dict(frames=frames,cut=dict(bridge=True,mute="route"))])
            spec["memory"]["route"]=trained["state"]
            after,=worker(spec,[untouched])
            for i,c in enumerate(cases):
                self.assertEqual(before[i]["ink"],c["target"])
                self.assertNotEqual(off[i]["ink"],c["target"])
                self.assertEqual(before[i]["plan"]["choice"],after[i]["plan"]["choice"])
                self.assertEqual(after[i]["ink"],cases[i^1]["target"])


if __name__=="__main__":
    unittest.main()
