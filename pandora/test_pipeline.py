"""Offline contracts. No private sessions, model or robot needed."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from mendel import travel
from . import needs, pipeline, travel_school as school, want_contract as contract

GOAL = "Can T1 remember a roll after stopping?"


class Pipeline(unittest.TestCase):
    def test_intake_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(
            contract, "body", return_value=({"evidence":["locator"]}, [])
        ):
            for goal, status in [(GOAL, "intake"), ("Help T1", "clarify")]:
                folder = Path(tmp)/status
                folder.mkdir()
                ctx = dict(operation=pipeline.OP, request=goal, origin="owner", source={},
                           sources=pipeline.sources(), constraints=dict(intake_only=True))
                pipeline.save(folder, "request", ctx)
                reader = pipeline.Recorder(folder, lambda *a, **k: "A")
                result = pipeline.execute(ctx, reader, lambda k,v: pipeline.save(folder,k,v))
                self.assertEqual(result["status"], status)
                self.assertFalse(result["release"])
                pipeline.save(folder, "pipeline", pipeline.stages(result))
                pipeline.save(folder, "evidence", result)
                pipeline.save(folder, "verified", pipeline.record(ctx,reader.calls,result))
                with patch.object(pipeline.hive,"consult",side_effect=AssertionError):
                    self.assertEqual(pipeline.verify(folder)["status"], status)
                self.assertEqual((folder/"sheet.json").exists(), status == "intake")
                if status == "intake":
                    self.assertEqual(pipeline.read(folder,"sheet")["sentence"], goal)
                    (folder/"sheet.json").write_text("{}")
                    with self.assertRaisesRegex(ValueError, "sheet"):
                        pipeline.verify(folder)

    def test_linked_discrepancy(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
                os.environ, PANDORA_NEEDS_DB=str(Path(tmp)/"test.sqlite")):
            with needs.database() as db:
                parent = needs.remember(db, dict(goal="Why did T1 wait?"))
            ctx = dict(request=GOAL, parent=parent)
            result = dict(status="seeking help", question="What was intended?", next_port="intent")
            one = pipeline.publish(Path(tmp)/"a", ctx, result, "a")
            two = pipeline.publish(Path(tmp)/"b", ctx, result, "b")
            self.assertEqual(one, two)
            with needs.database() as db:
                edges = {tuple(r) for r in db.execute("SELECT dependent,prerequisite FROM links")}
                self.assertEqual(edges, {(parent,one["need"]),(one["need"],one["child"])})
                self.assertEqual(needs.get(db,one["need"])["state"], "seeking help")

    def test_genome_is_data(self):
        parent = travel.write(1)
        child = travel.vary(parent,14)
        self.assertEqual(parent["delay_ticks"],1)
        self.assertEqual(travel.say_back(travel.grow(child)),child)
        for bad in (dict(child, intent="east"), dict(child, delay_ticks=True), dict(child, seed=4)):
            with self.assertRaises(ValueError):
                travel.grow(bad)

    def test_matched_histories(self):
        data = school.cases()
        free, blocked, shove, veto, wait = data["development"][:5]
        self.assertEqual(free["packets"][-4:],blocked["packets"][-4:])
        self.assertNotEqual(free["packets"],blocked["packets"])
        self.assertGreater(shove["mm"],0)
        self.assertNotEqual(veto["requested"], wait["requested"])
        self.assertEqual(veto["packets"],wait["packets"])
        self.assertEqual(set(wait["packets"][0]), {"increment","delivered","query"})
        data["exam"] = data["development"][:5]
        result = school.investigate(1, data, [dict(id=1, packets=[
            dict(p,query=[0,0]) for p in wait["packets"]])], 5)
        self.assertTrue(result["work"])
        self.assertTrue(school.passes(result["candidates"][1]["development"],7))
        self.assertEqual(result["restarts"],6)
        self.assertIsNone(result["replay"][0]["forecast_mm"])
        self.assertFalse(result["screen"])

