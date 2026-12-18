"""Independent checks for the recorded narrow-mark pupils."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from . import escher_fine as fine
from . import escher_retention as memory

tree=fine.tree
HOME=tree.HOME/"escher/fine"


class Fine(unittest.TestCase):
    def test_blind(self):
        small=[100,110,120]*len(tree.GRID)
        a=fine.observe(small,1)
        for i in a[1]:
            small[i*3:i*3+3]=[0,255,255]
        b=fine.observe(small,1)
        self.assertEqual(a[0],b[0])
        self.assertEqual(a[2],b[2])
        self.assertEqual(a[4],b[4])

    def test_pairs(self):
        rows=list(fine.samples(39411,800,True,True))
        for i,(p,a,k) in enumerate(rows):
            if k=="thread":
                q,b,g=rows[i+1]
                self.assertEqual((b,g),(0,"gap"))
                self.assertNotEqual(p[12],q[12])
        for seed in fine.SEEDS:
            saved=json.loads((HOME/"exposure"/f"eye-{seed}.json").read_bytes())
            y=fine.frozen(saved,[fine.exposure(p) for p,a,k in rows])
            report=json.loads((HOME/"exposure/eyes.json").read_bytes())
            self.assertEqual(fine.matched(rows,y),report["runs"][fine.SEEDS.index(seed)]["paired_exam"])

    def test_restart(self):
        saved=json.loads((HOME/"quarters.json").read_bytes())
        def replay(checkpoint,cut=None):
            return tree.assemble([r["tests"] for r in memory.read_quarters(checkpoint,cut)])
        actions=replay(saved)
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"repeat.png"
            tree.print_actions(path,actions,saved["box"])
            self.assertEqual(path.read_bytes(),(HOME/"quarters-eye.png").read_bytes())
        shifted=dict(saved,states=saved["states"][1:]+saved["states"][:1])
        swapped=replay(shifted)
        split=replay(saved,dict(split=True))
        rgb=fine.capture()
        target=[tree.closest(p,saved["box"]) for p in zip(*[rgb[k::3] for k in range(3)])]
        matches=[sum(x==y for x,y in zip(row,target,strict=True)) for row in (actions,swapped,split)]
        print("Exact pigments after restart, address shift and field cut",matches)
        self.assertGreater(matches[0],max(matches[1:]))


if __name__=="__main__":
    unittest.main()
