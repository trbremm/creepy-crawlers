"""Fixture language calls. Real compilers, field and twin. No Bluetooth."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from . import t1, t1_policy, server


def samples(distances):
    return [
        dict(t=i * 0.1, radius_mm=x, speed_mm_s=0, pitch_degrees=0)
        for i, x in enumerate(distances)
    ]


def fixture():
    recording = dict(
        id=6,
        units=30,
        duration_ms=225,
        volts=3.78,
        heading=0,
        frames=samples([0, 2, 3, 3, 1, 0, 0, 0, 0]),
    )
    return [recording], [4], 0.08


def answers():
    return [
        "missing measurement",
        "speed_mm_s 1 1 1",
        "radius_mm 2 3 3",
        "1 100 uncertain",
        "0 100 uncertain",
        "15 200 different",
        "0 100 same",
        "check final position",
        "simulation only",
    ]


class Discovery(unittest.TestCase):
    def test_search_is_generic(self):
        # Reverse which feature is informative. The search must follow the labels.
        for feature in t1.SENSORS:
            a, b = samples([0] * 8), samples([0] * 8)
            for f in b:
                f[feature] = 4
            rounds = [dict(gene=["speed_mm_s", 10, 4, 2], errors=[True])]
            chosen = t1.t1_search.repair(
                lambda *a, **kw: "0",
                t1.SENSORS,
                t1.readout,
                [(a, False), (b, True)],
                rounds,
            )
            self.assertEqual(chosen[0], feature)
            self.assertTrue(t1.readout(chosen, b)[-1])
            self.assertFalse(t1.readout(chosen, a)[-1])

    def test_wait_is_valid(self):
        policy = t1_policy.develop(
            lambda *a, **kw: "0 100 uncertain", "move", "move", [], [], []
        )
        program = t1_policy.compile_policy(policy)
        for history in (
            [],
            [{"result": None}],
            [{"result": True}],
            [{"result": False}],
        ):
            self.assertEqual(
                t1_policy.decide(program, [{"units": 0}], history)["units"], 0
            )

    def test_gene(self):
        with self.assertRaises(ValueError):
            t1.compile_reader(["radius_mm", 1, 2, 3])
        self.assertEqual(
            t1.readout(["radius_mm", 2, 3, 3], samples([2, 3, 2, 0])),
            [False, False, True, False],
        )
        with self.assertRaises(ValueError):
            t1_policy.develop(
                lambda *a, **kw: "initial 31 200 same", "", "", [], [], ""
            )

    def test_assessor(self):
        frames = samples([0, 3, 3, 3, 3])
        self.assertTrue(t1.score(frames, 0.1))
        frames[-1]["speed_mm_s"] = 20
        self.assertFalse(t1.score(frames, 0.1))
        self.assertFalse(t1.score(samples([0, 3, 3, 3, 0]), 0.1))

    def test_audit_and_privacy(self):
        with (
            TemporaryDirectory() as tmp,
            patch.dict(os.environ, PANDORA_NEEDS_DB=str(Path(tmp) / "db")),
            patch.object(t1, "history", return_value={"body": "fixture"}),
            patch.object(t1, "examples", return_value=fixture()),
            patch.object(t1.hive, "model_hash", return_value="fixture"),
            patch.object(t1.hive, "consult", side_effect=answers()),
        ):
            folder = Path(tmp) / "audit"
            result = t1.grow("move T1", folder)
            self.assertTrue(result["reader_passed"])
            self.assertTrue(result["field_effect"])
            self.assertEqual(len(result["rounds"]), 2)
            self.assertEqual(result["controls"]["held"]["units"], 0)
            self.assertTrue(result["changed"]["sensor_cut"])
            self.assertEqual(result["simulation"]["0.24"]["next"]["units"], 0)
            self.assertIn("review", server.discovery(False))
            public = server.discovery(True)
            for name in ("review", "hypothesis", "gap", "goal", "digest", "source"):
                self.assertNotIn(name, public)
            with self.assertRaisesRegex(ValueError, "approval mismatch"):
                t1.release(folder, "incorrect")
            path = folder / "evidence.json"
            edited = json.loads(path.read_bytes())
            edited["proposal"]["units"] = 30
            path.write_text(json.dumps(edited))
            with self.assertRaisesRegex(ValueError, "audit mismatch"):
                t1.verify(folder)

    def test_incomplete_block(self):
        receipt = dict(reader=False, field=True, digest="test", changed={"held": True})
        with (
            TemporaryDirectory() as tmp,
            patch.object(t1, "verify", return_value=receipt),
            patch.object(t1, "history", return_value={}),
            patch.object(t1.subprocess, "run") as hardware,
        ):
            (Path(tmp) / "request.json").write_text('{"source":{}}')
            with self.assertRaisesRegex(ValueError, "qualification"):
                t1.release(tmp, "test")
            hardware.assert_not_called()

    def test_release_consumed_even_on_transport_failure(self):
        import sqlite3
        import subprocess

        receipt = dict(
            reader=True,
            field=True,
            digest="test",
            changed={"held": True},
            proposal=dict(units=12, duration_ms=200),
        )
        with (
            TemporaryDirectory() as tmp,
            patch.object(t1, "verify", return_value=receipt),
            patch.object(t1.needs, "location", return_value=Path(tmp) / "db"),
            patch.object(t1, "history", return_value={"records": [{"id": 6}]}),
            patch.object(
                t1.workbench,
                "recording",
                return_value=(None, {"address": "fixture"}, None),
            ),
            patch.object(
                t1.subprocess,
                "run",
                side_effect=subprocess.CalledProcessError(1, "fixture"),
            ) as hardware,
        ):
            (Path(tmp) / "request.json").write_text('{"source":{"records":[{"id":6}]}}')
            with t1.needs.database() as db, db:
                t1.needs.event(db, 1, "T1 proposal", {"digest": "test"})
            with self.assertRaises(subprocess.CalledProcessError):
                t1.release(tmp, "test")
            with self.assertRaises(sqlite3.IntegrityError):
                t1.release(tmp, "test")
            hardware.assert_called_once()
            args = hardware.call_args.args[0]
            self.assertEqual(args[args.index("--pulse-units") + 1], "12")
            self.assertEqual(args[args.index("--pulse-ms") + 1], "200")
