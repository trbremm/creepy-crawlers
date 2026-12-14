"""Reproduce the finite shelf. No training, hardware or sampled starts."""
from itertools import product, combinations
import unittest

from pathlib import Path
from .relations import (RAILS, artifacts, closure, descriptor, graft, indexed, join,
                        plan, table)



def run(tree, fold=False):
    cases = artifacts.build(descriptor(tree, fold))["payload"]["cases"]
    return tuple(int(c["trace"][0][0]) for c in cases)


def balanced(word):
    if len(word) == 1:
        return word[0]
    m = len(word) // 2
    return [balanced(word[:m]), balanced(word[m:])]


class Relations(unittest.TestCase):
    def test_third_output(self):
        rows = [dict(a=a,b=b) for a,b in product([False,True],repeat=2)]
        for fixed in (True,False):
            functions = set()
            for lo,hi in product(RAILS, repeat=2):
                artifact = artifacts.build(indexed(lo,hi,fixed=fixed))
                out = list(artifacts.stream(artifact["payload"],rows))
                self.assertEqual([dict(a=r["a"],b=r["b"]) for r in out],rows)
                signal = tuple(int(r["answer"]) for r in out)
                functions.add(signal)
                if (lo,hi) == ("I","X") and not fixed:
                    self.assertEqual(signal,(0,1,1,0))
            self.assertEqual(len(functions),4 if fixed else 16)

    def test_closure(self):
        self.assertEqual(closure("XZ"), {(0,1): "", (1,0): "X", (0,0): "Z", (1,1): "ZX"})
        self.assertTrue(all(len(closure(k)) < 4 for k in RAILS))
        self.assertEqual(plan("H", "X"), {"missing_one_of": ["Z", "H"]})
        for a,b,c in product(RAILS, repeat=3):
            self.assertEqual(run([[a,b],c]), run([a,[b,c]]))
        for bad in ([], ["X"], ["I","Q"], 1):
            with self.assertRaises(ValueError):
                descriptor(bad)

    def test_cuts(self):
        pairs = list(product(RAILS, repeat=2))
        baseline = {p: run(list(p)) for p in pairs}
        for p in pairs:
            self.assertEqual(baseline[p], run(list(p), True))
        equal = [(p,q) for p,q in combinations(pairs,2) if baseline[p] == baseline[q]]
        results = {}
        for edit in RAILS:
            actual = {(a,b): run([a,[edit,b]]) for a,b in pairs}
            for a,b in pairs:
                for x in range(2):
                    mid = RAILS[edit][RAILS[a][x]]
                    self.assertEqual(actual[a,b][x], RAILS[b][mid])
            results[edit] = sum(actual[p] != actual[q] for p,q in equal)
            if edit == "X":
                self.assertEqual(actual["I","I"], actual["X","X"])
                self.assertNotEqual(actual["Z","I"], actual["I","Z"])
            if edit == "Z":
                self.assertEqual((actual["I","I"], actual["X","X"]), ((0,0),(1,1)))
        print("Equal pairs", len(equal), "split by edit", results)
        self.assertEqual((len(equal),results), (32,dict(I=0,X=16,Z=12,H=12)))
        for p,q in equal:
            for tail in RAILS.values():
                self.assertEqual(join(baseline[p],tail), join(baseline[q],tail))

    def test_scale(self):
        for n in (1,2,4,8):
            passed = 0
            for w in product(RAILS, repeat=n):
                rail = (0,1)
                for k in w:
                    rail = join(rail, RAILS[k])
                self.assertEqual(table(balanced(w)), rail)
                passed += rail[0] != rail[1]
            print(n, passed, "/", 4**n)
            self.assertEqual(passed, 2**n)
        parent = balanced("XIXI")
        twins = [parent, parent]
        child = graft(twins,"RLL","Z")
        self.assertEqual(twins, balanced("XIXIXIXI"))
        self.assertEqual(child[0], parent)
        self.assertEqual((run(child),run(twins)), ((1,1),(0,1)))
        with self.assertRaises(ValueError):
            graft(twins, "LLLL", "Z")

    def test_domains(self):
        # Least significant column first. For addition the local pair
        # kills, propagates, or generates a carry. A sum bit uses parity.
        paths = {w: run(balanced(w)) for w in product(RAILS, repeat=4)}
        for a,b,x in product(range(16), range(16), range(2)):
            w = tuple("ZIH"[((a>>i)&1)+((b>>i)&1)] for i in range(4))
            self.assertEqual(paths[w][x], (a+b+x)//16)
        for a,b,x in product(range(2), repeat=3):
            self.assertEqual(run(["IX"[a],"IX"[b]])[x], (a+b+x)%2)
        for w, outputs in paths.items():
            for x,y in enumerate(outputs):
                # Signed heading and truth of a nested clause.
                direction = 2*x-1
                clause = bool(x)
                for k in w:
                    if k == "X":
                        direction *= -1
                        clause = not clause
                    elif k == "Z":
                        direction = -1
                        clause = clause and False
                    elif k == "H":
                        direction = 1
                        clause = clause or True
                self.assertEqual(2*y-1, direction)
                self.assertEqual(y, clause)
                swapped = tuple(k.translate(str.maketrans("ZH","HZ")) for k in w)
                self.assertEqual(paths[swapped][1-x], 1-y)

    def test_inheritance(self):
        if not Path(__file__).with_name("robot.py").exists():
            self.skipTest("Optional robot registry absent. See RELATIONS.md")
        from .robot import compile_robot
        dna = artifacts.read(Path(__file__).parent / "robots/frankenbolt.json")
        dna["genes"].append(dict(id="seam",part="relation",inputs={"bit":"heading.reverse"},
                                 params={"tree":["X","X"]}))
        dna["genes"][3]["inputs"]["reverse"] = "seam.answer"
        compile_robot(dna)  # unchanged stored actuator checks
        for edit, expected in [("I","18/25"),("X","-18/25"),("Z","18/25"),("H","-18/25")]:
            tree = ["I",[edit,"I"]]
            dna["genes"][-1]["params"]["tree"] = tree
            case = dna["cases"][0]
            case.update(ticks=1, inputs={"x_m":{"default":1},"park":{"default":False}},
                        checks=[dict(tick=0,port="drive_mps",equals=expected)])
            compile_robot(dna)
