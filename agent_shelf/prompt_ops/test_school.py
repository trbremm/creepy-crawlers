import json
import unittest
from itertools import product
from .school import experiment, score
from .machine import run, program, records, move, REVIEW, HERE
from .surfaces import prompts, NAMES, cases


class School(unittest.TestCase):
    def test_replay(self):
        self.assertEqual(set(records()),set(prompts()))
        self.assertEqual(experiment(),json.loads((HERE/"report.json").read_text()))

    def test_contract(self):
        names = NAMES[0].split()
        scene = next(cases(NAMES[0]))[1]
        bad = program("last",shared=True)
        for nodes in [bad, REVIEW[:-1], REVIEW+REVIEW, [REVIEW[0]]+REVIEW]:
            with self.assertRaises(ValueError):
                run(nodes,scene,names)
        with self.assertRaises(ValueError):
            run(REVIEW,scene,names,{})
        with self.assertRaises(ValueError):
            run(REVIEW,scene[:2],names)

    def test_reference(self):
        exact = program()
        exact[2][-1] = exact[3][-1] = "exact"
        for group in NAMES:
            for (a,b,c),s in cases(group):
                names = group.split()
                out = run(exact,s,names)
                self.assertEqual(out["answer"], "close" if a==b else "challenge")
                self.assertEqual(out["prompts"],[])
                for name in names:
                    t = move(s,name,"last")
                    self.assertEqual(t,move(t,name,"last"))
                    self.assertEqual(dict(t),dict(s))
                    self.assertEqual(t[-1][0],name)
                self.assertEqual(run(program(),s,names)["state"],run(program(reverse=True),s,names)["state"])
        self.assertEqual(REVIEW,program("last","last"))

    def test_qwen(self):
        source = HERE.parent/"information/pair1"
        def saved(key):
            return int(json.loads((source/(key+".json")).read_text())["raw"])
        d = experiment()
        self.assertEqual(d["wire"]["qwen"],[saved(f"wire-{i}-0") for i in range(4)])
        self.assertEqual(d["archive"]["qwen"],[[saved(f"scene-{i}-{j}") for j in range(3)] for i in range(8)])

    def test_selector(self):
        import torch
        from transformer_shelf.radial import radial
        torch.set_num_threads(1)
        for seed in (11,29,47):
            block = radial("branch", seed)
            def select(u,v,w):
                return int(block.bits(torch.tensor([[u,v,w]])).item())
            for u,v,w in product(range(2),repeat=3):
                self.assertEqual(select(u,v,w),w if u else v)
            for group in NAMES:
                self.assertEqual(score(group,REVIEW),score(group,program("last","last","selector"),select))

