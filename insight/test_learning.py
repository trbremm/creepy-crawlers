"""Synthetic negative controls plus the public installed replay in HOMEOSTASIS.md."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import harvest, learning, neighbours, pupils


class Practice(unittest.TestCase):
    def test_infer_and_reversal(self):
        stream = [0, 4, 7, 2]
        rows = [(stream, "A", [1, 0, 1]), (stream, "B", [0, 0, 0])]
        self.assertEqual(pupils.infer("position", rows), {"A": 1, "B": 2})
        self.assertEqual(pupils.infer("position", [(s, "B" if c == "A" else "A", v)
                                                   for s,c,v in rows]), {"A": 2, "B": 1})
        for bad in (rows[:1], rows + [(stream, "A", [0,0,0])]):
            with self.assertRaises(ValueError):
                pupils.infer("position", bad)

    def test_query_checks_the_untouched_eye(self):
        from pandora.seam_port import edit_stream
        stream = edit_stream("00", ["E1", "W1", "E0"])
        self.assertEqual(stream, [0, 4, 7, 2])
        data = dict(snapshot="test", studies={"s":dict(examiner="position")},
                    learning=dict(readers={"position":dict(rules={"AB":{"A":1,"B":2}})}))
        self.assertEqual(pupils.recall(data, "s", "AB", "A", stream)["answer"], [1,0,1])
        with self.assertRaisesRegex(ValueError, "untouched"):
            pupils.recall(data, "s", "AB", "A", [0,4,7,3])

    def test_silence_repeats_and_cut(self):
        model = dict(zip("KMPR", pupils.TAGS))
        self.assertEqual(pupils.read(model, [0, 4, 4], "K"), [0, 0, 0])
        self.assertEqual(pupils.read(model, [0, 4, 4], "M"), [1, 0, 0])
        self.assertEqual(pupils.read(model, [0, 0], "K"), [None]*3)
        example = ([0, 4], "K", [0, 0, 0], [0, 4, 4], [0, 0, 0], [None]*3)
        other = dict(model, K="repeat")
        self.assertEqual(pupils.check(model, other, [example])["cut_disagreements"], 1)
        for twin, case in [(model, example), (other, (*example[:-1], [0,0,0])),
                           (other, (*example[:4], [1,0,0], [None]*3))]:
            with self.assertRaises(ValueError):
                pupils.check(model, twin, [case])

    def test_only_unique_matching_public_contract(self):
        row = dict(kind="authored", parts=sorted(pupils.PARTS))
        pins = dict.fromkeys(pupils.evidence("event"), "hash")
        sample = dict(anchors=list(pins))
        self.assertEqual(learning.contract(row, sample, pins)[0], "event")
        for bad in list(pins):
            self.assertIsNone(learning.contract(row, sample, {k:v for k,v in pins.items() if k != bad})[0])
        self.assertIsNone(learning.contract(dict(row,kind="adapted"), sample, pins)[0])
        pins.update(dict.fromkeys(pupils.evidence("position")))
        self.assertIsNone(learning.contract(row, dict(anchors=list(pins)), pins)[0])

    def test_one_supplier_two_studies_no_credit_leak(self):
        ids = ["one", "two", "missing", "manual"]
        data = dict(epoch=1, pins=dict.fromkeys(pupils.evidence("event")),
                    studies={k:dict(words={}, peers=[], anchors=list(pupils.anchors("event")))
                             for k in ids})
        data["studies"]["missing"]["anchors"] = []
        out = dict(summary={}, studies={k:dict(kind="authored", status="unmapped",
                                              parts=sorted(pupils.PARTS)) for k in ids})
        out["studies"]["manual"]["status"] = "manual"
        with patch.object(pupils,"learn",return_value={"rules":{}}) as learn:
            learning.consolidate(out, data)
            learn.assert_called_once_with("event", 1)
        self.assertEqual(out["summary"]["learning"]["covered"], ["one","two"])
        self.assertEqual(out["learning"]["families"][0]["studies"], ["missing"])
        self.assertNotIn("examiner", out["studies"]["manual"])
        self.assertEqual(out["studies"]["one"]["status"], "unmapped")

    def test_verified_recipe_keeps_only_its_matching_examiner(self):
        for port, goal in (("position", "position"), ("event", "relation")):
            pins = dict.fromkeys(pupils.evidence(port))
            for actual, anchors, active in ((goal, list(pins), True),
                                            ("other", list(pins), False),
                                            (goal, [], False)):
                row = dict(status="verified", kind="authored", goal=actual,
                           bindings=dict.fromkeys(pupils.PARTS))
                result = dict(studies={"study": row}, summary={})
                lesson = dict(words={}, peers=[], anchors=anchors)
                with patch.object(pupils, "learn", return_value={"rules": {}}):
                    learning.consolidate(result, dict(epoch=2, pins=pins,
                                                     studies={"study": lesson}))
                stats = result["summary"]["learning"]
                self.assertEqual(row.get("examiner"), port if active else None)
                self.assertEqual(stats["examined"], 0)
                self.assertEqual(stats["covered"], [])
                self.assertEqual(stats["verified_with_examiner"], ["study"] if active else [])
                self.assertEqual(result["learning"]["families"], [])

    def test_promotion_preserves_prior_rule_and_disables_stale_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp)/"latest.json"
            a = dict(verified=dict(recipes={}, proofs={}, studies={}),
                     learning=dict(readers={"event":{"rules":{"K":"change"}}}))
            harvest.promote(f, a, deepcopy(a), False)
            raw = f.read_bytes()
            b = deepcopy(a)
            b["learning"]["readers"]["event"]["rules"]["K"] = "repeat"
            for first, second, pause in [(a,b,False), (a,a,True), (b,b,False)]:
                with self.assertRaises(ValueError):
                    harvest.promote(f, first, second, pause)
                self.assertEqual(f.read_bytes(), raw)
            removed = dict(a, learning=dict(readers={}))
            harvest.promote(f, removed, deepcopy(removed), False)
            self.assertEqual(removed["learning"]["retained"], {"event":{"K":"change"}})
            with self.assertRaises(ValueError):
                harvest.promote(f,b,b,False)

    def test_no_retrieval_win_on_a_tie(self):
        keys = [str(n) for n in range(100)]
        rows = {k:neighbours.features(dict(parts=["same"], title="same")) for k in keys}
        labels = {k:set() for k in keys}
        summary, exams = neighbours.train(rows, labels, keys)
        self.assertEqual(summary["status"], "inconclusive")
        self.assertFalse(any("suggestion" in r for r in exams.values()))
        for i,k in enumerate(keys):
            word = chr(97+i//5)*4
            rows[k]["title"] = [word]
            labels[k] = set(keys[i//5*5:i//5*5+5]) - {k}
        summary, exams = neighbours.train(rows,labels,keys)
        self.assertEqual(summary["hits"],summary["held_out"])
        self.assertEqual(summary["status"],"suggestions")
