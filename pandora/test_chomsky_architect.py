import json
from types import SimpleNamespace
import unittest

from chomsky import architect as arch
from chomsky.grammar import Grammar
from pandora import chomsky_architect as school


class Architecture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panels = school.archive()
        cls.rules = arch.infer([text for text,_ in cls.panels["fit"]])
        cls.g = Grammar(cls.rules)
        cls.examples = school.ROOT/"chomsky/examples"

    def read(self, text):
        words, tokens = arch.scan(text, self.rules)
        tree = self.g.parse(tokens)["tree"]
        return arch.lower(tree, words, self.rules)

    def test_inference(self):
        self.assertEqual(self.rules, json.loads((school.OUTPUT/"grammar.json").read_bytes()))
        self.assertFalse(self.g.conflicts)
        for text in ("other sign X=1 Y=9 ->", "other sign X=1 Y=9 -> 1\nother sign X=2 Y=7 ->"):
            _, tokens = arch.scan(text, self.rules)
            self.assertTrue(self.g.parse(tokens)["ok"])
            self.assertFalse(self.g.parse(tokens[:-1])["ok"])
        fixed = arch.infer([t for t,_ in self.panels["fit"] if len(t.splitlines()) == 7])
        self.assertEqual(len(fixed), 2)
        with self.assertRaises(ValueError):
            arch.scan("other sign X=0 Y=9 ->", self.rules)

    def test_distinguishing_and_equivalent(self):
        def message(name):
            return self.read((self.examples/name).read_text())
        old, new, alias = [arch.compile_map(message(k+".txt"), 3, True) for k in ("old", "new", "alias")]
        self.assertEqual(arch.semantics(new), arch.semantics(alias))
        self.assertEqual(arch.encode(new), arch.encode(alias))
        self.assertNotEqual(arch.semantics(old), arch.semantics(new))
        opts = SimpleNamespace(seed=11, file=self.examples/"old.txt", compare=self.examples/"new.txt", demo=None)
        result = school.bench(opts)
        self.assertEqual(result["counterexample"], dict(inputs=(1,2), answers=[1,2]))
        self.assertEqual([r["answer"] for r in result["messages"]], [2,9])

    def test_every_binding_roundtrips(self):
        for panel in self.panels.values():
            for text,_ in panel:
                compiled = arch.compile_map(self.read(text), 3, True)
                recovered = arch.decode(arch.encode(compiled))
                self.assertEqual(compiled, recovered)
                self.assertEqual(compiled, arch.unpack(arch.pack(compiled)))
                for key in compiled[0]:
                    for pair in arch.DOMAIN:
                        self.assertEqual(arch.evaluate((compiled[0],key,pair)),
                                         arch.evaluate((recovered[0],key,pair)))

    def test_wire(self):
        message = "field moss:Y?0:29"
        self.assertEqual(arch.evaluate(arch.unpack(message)), 9)
        self.assertIsNone(arch.evaluate(arch.unpack("?field moss:29")))
        for invalid in ("?1:29", "field moss:Y;field moss:X?0:29", "field moss:Y?0:20"):
            with self.assertRaises(ValueError):
                arch.unpack(invalid)

    def test_missing_and_invalid_evidence(self):
        query = "day tag X=8 Y=9 ->"
        frame = self.read("day tag X=1 Y=1 -> 1\n"+query)
        self.assertIsNone(arch.evaluate(arch.compile_map(frame, 3, True)))
        with self.assertRaises(ValueError):
            arch.compile_map(self.read("day tag X=1 Y=2 -> 3\n"+query), 3, True)

    def test_held_out_and_controls(self):
        self.assertEqual([len(v) for v in self.panels.values()], [120,1,40,127])
        for seed in school.SEEDS:
            pupil = json.loads((school.OUTPUT/f"{seed}.json").read_bytes())
            self.assertEqual(pupil["before"][13]["utility"], pupil["before"][15]["utility"])
            self.assertEqual(pupil["choice"], 15)
            self.assertEqual(len(set(pupil["bids"])), 19)
            self.assertEqual(pupil["panels"]["siblings"]["live"]["correct"], 127)
            self.assertEqual(pupil["panels"]["transfer"]["live"]["unknown"], 16)
            board = school.chomsky.grow(school.chomsky.write(seed))
            job = dict(saved=pupil["checkpoint"], auction={"rounds": 0})
            live, split, frozen = school.worker(board, [
                job, dict(job, cut={"split": True}), dict(auction={"rounds": 0})])
            self.assertEqual(live["state"], pupil["checkpoint"])
            self.assertEqual(live["choice"], 15)
            self.assertNotEqual(split["choice"], live["choice"])
            self.assertNotEqual(frozen["choice"], live["choice"])
