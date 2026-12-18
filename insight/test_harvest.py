"""Synthetic extraction and admission controls. No installed state is touched."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from insight import events, growth, harvest
from mendel.experiment import load


class Harvest(unittest.TestCase):
    def test_transfer_needs_sources_and_output(self):
        rules = list(harvest.templates(load(growth.GROWN)))
        row = dict(kind="authored", parts=["Pandora", "Mendel"],
                   sources=sorted(events.CONTRACT[0]))
        self.assertEqual(harvest.bind(row,rules)["goal"],"paired-events")
        for broken in (dict(parts=["Mendel"]), dict(parts=["Pandora","unknown"]),
                       dict(sources=row["sources"][1:]), dict(kind="draft")):
            self.assertNotEqual(harvest.bind(row|broken,rules)["status"], "verified")

    def test_conflict_or_pause_keeps_previous(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"latest.json"
            good = dict(verified=dict(recipes={"a":1},studies={},proofs={}))
            harvest.promote(path,good,good,False)
            before = path.read_bytes()
            for a,b,paused in [(good,{},False),(good,good,True),
                               (dict(verified={"recipes":{}}),dict(verified={"recipes":{}}),False)]:
                with self.assertRaises(ValueError):
                    harvest.promote(path,a,b,paused)
                self.assertEqual(path.read_bytes(),before)

    def test_new_study_and_changed_evidence(self):
        # A definition under another ID can reuse an operation. Neither its
        # procedure text nor a forged receipt can supply the operation.
        gene = dict(id="example",parts=["Flash detector"],phase="ship",
                    procedure="this is inert data",related=[])
        anchor = "autobrain/dna/parity.py"
        import hashlib
        digest = hashlib.sha256(b"local").hexdigest()
        pub = dict(genome=gene,sha256={anchor:digest})
        raw = {"docs/argiope/catalog.json":json.dumps(dict(experiments=[pub])).encode(),
               "experiments/example.json":json.dumps(gene).encode()}
        rules = list(harvest.templates(load(growth.GROWN)))
        for actual, expected in [(b"local","verified"),(b"changed","unmapped")]:
            with patch.object(harvest.health,"git",return_value=b"experiments/example.json\n"), \
                 patch.object(harvest.health,"blobs",side_effect=[raw,{anchor:actual}]), \
                 patch.object(harvest,"load",return_value=dict(files={anchor:digest})):
                row = harvest.inputs(Path("."),"rev")["studies"]["example"]
                self.assertEqual(harvest.bind(row,rules)["status"], expected)

    def test_swapped_only_cannot_pass(self):
        from insight import ROOT, catalog
        wrong = [op for op in events.OPS if op.name!="event-inhibit"]
        with self.assertRaisesRegex(ValueError,"conflict"):
            growth.select("paired-events",wrong,load(growth.BASE),catalog(ROOT))
