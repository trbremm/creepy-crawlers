"""Genome, isolated material, recorded counterfactual and voice controls."""
from unittest import TestCase
from .voice import write,develop,load,ROOT
from .voice_probe import probe


class Voice(TestCase):
    def test_closed_genome(self):
        for name in ("spark","yang"):
            gene=write(name)
            board=develop(gene)
            self.assertEqual(len(board["voice"]["edges"]),430)
            self.assertEqual(len(set(board["voice"]["inputs"])),8)
            gene["responses"]=[1]*8
            with self.assertRaises(ValueError):
                develop(gene)

    def test_single(self):
        root=ROOT/"frankenbolt-voice"
        data=probe(load(root/"1701.json"))
        self.assertEqual(data,load(root/"probe.json"))
        for e in data["changes"]:
            self.assertTrue(e["delta"])
            self.assertNotEqual(e["delta"][-1]["live"],e["delta"][-1]["fork"])
        self.assertEqual(data["response"]["arrivals"],[2]*8)

    def test_unchanged(self):
        rows=load(ROOT/"frankenbolt-voice/1701.json")
        choice=dict(i=1,tick=4,channel=rows[4]["row"][1]["rx"])
        change,=probe(rows,choice)["changes"]
        for d in change["delta"]:
            self.assertEqual(d["peakStrainDelta"],0)
            self.assertEqual(d["liveByte"],d["forkByte"])
