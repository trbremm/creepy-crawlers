import json
from pathlib import Path
import tempfile
import unittest

from . import recursive_lab as lab


def load(name):
    return json.loads((lab.ROOT/name).read_bytes())


class RecursiveLabTests(unittest.TestCase):
    def test_same_input_opposite_observation(self):
        rows = [dict(x=0, y=1, z=0), dict(x=0, y=2, z=1)]*2
        test = lab.challenge(rows, ["x"], "y", "z")
        self.assertEqual(len(test["coarse"]["lost"]), 4)
        self.assertEqual(test["refined"]["lost"], [])
        self.assertEqual(test["refined"]["pairs"], 2)
        with self.assertRaises(ValueError):
            lab.collisions(rows, ["z"], "z")
        rows[0]["z"] = None
        with self.assertRaises(ValueError):
            lab.collisions(rows, ["x"], "z")

    def test_missing_and_mismatched_forks(self):
        school, exposure, night = map(load, (lab.SCHOOL, lab.EXPOSURE, lab.NIGHT))
        with self.assertRaises(ValueError):
            lab.archives(school, exposure, night[:-1])
        exposure[1]["originalSlip"] += 1
        with self.assertRaises(ValueError):
            lab.archives(school, exposure, night)

    def test_no_self_teaching(self):
        forks = load(lab.SCHOOL)["forks"]
        trial = lab.dream(forks)["trials"][0]
        for row in forks[0]["rows"]:
            row.update(places=1, stalls=0)
        changed = lab.dream(forks)["trials"][0]
        self.assertEqual(trial["proposed"], changed["proposed"])
        self.assertNotEqual(trial["actual"], changed["actual"])

    def test_no_claim_when_probe_missing(self):
        q = lab.questions({}, {k: {"status": "no repeats"} for k in ("grip", "replay")}, [])
        self.assertEqual(q["sensing"]["question"], "Check physical exposure")
        self.assertIn("Missing", q["exchange"]["evidence"])

    def test_bounded_needs(self):
        for children in (["root"], ["a", "b", "c", "d"]):
            with tempfile.TemporaryDirectory() as home:
                with lab.needs.database(Path(home)/"test.db") as db:
                    with self.assertRaises(ValueError):
                        lab.record(db, "goal", {"root": dict(question="?", children=children)})

    def test_missing_capacity_arm(self):
        data = load(lab.GROW)
        data["rows"].pop()
        with self.assertRaises(ValueError):
            lab.assess(None, data, None)

    def test_replay_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"run"
            result = lab.report(out)
            for guides in result["dictionary"].values():
                self.assertIn("pandora/DISTINCTION.md", guides)
            self.assertTrue(result["challenges"]["teaching"]["coarse"]["lost"])
            self.assertEqual(result["challenges"]["teaching"]["refined"]["pairs"], 0)
            with self.assertRaises(FileExistsError):
                lab.report(out)
            self.assertEqual(result, lab.report(out, True))
            with lab.needs.database(out/"needs.sqlite3") as db, db:
                db.execute("DELETE FROM links")
            with self.assertRaises(ValueError):
                lab.report(out, True)
