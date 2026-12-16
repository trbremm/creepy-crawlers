"""No Bluetooth. Power vetoes, motion evidence, retention and transfer."""

import json
import os
import unittest
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from pandora import needs
from pandora.bolt import snapshot
from sphero import hardware
from sphero import operation as op
from sphero.check_hardware import Fixture, raw


class Power(unittest.TestCase):
    def test_veto_all_drives(self):
        for state, charger in [
            ("OK", 2),
            ("OK", 3),
            ("OK", 0),
            ("LOW", 1),
            ("CRITICAL", 1),
            ("UNKNOWN", 1),
        ]:
            for mode in ("pulse", "controller", "deploy"):
                with self.subTest(state=state, charger=charger, mode=mode):
                    f = Fixture([])
                    f.toy.get_battery_voltage_state = lambda state=state: SimpleNamespace(
                        name=state
                    )
                    f.toy.get_charger_state = lambda charger=charger: charger
                    trace = StringIO()
                    with self.assertRaisesRegex(RuntimeError, "blocked"):
                        f.run(lambda *_: self.fail("called controller"), trace, mode)
                    self.assertEqual(f.calls, ["wake", "closed"])
                    self.assertFalse(json.loads(trace.getvalue())["allowed"])

    def test_unavailable_sensor(self):
        f = Fixture([])
        f.toy.get_battery_voltage = lambda: float("nan")
        self.assertFalse(hardware.inspect_power(f.toy)["allowed"])
        del f.toy.get_battery_voltage
        self.assertFalse(hardware.inspect_power(f.toy)["allowed"])
        legacy = SimpleNamespace(
            get_power_state=lambda: SimpleNamespace(
                state=SimpleNamespace(name="OK"), voltage=3.9
            )
        )
        self.assertTrue(hardware.inspect_power(legacy)["allowed"])

    def test_drop_during_control(self):
        f = Fixture([(100, raw(0, 0)), (100.1, raw(0, 0))])

        def step(sample, frame):
            if frame:
                alerts[0].put("LOW")
            return {"speed": 0.1, "heading": 0}

        alerts = []
        with patch.object(
            hardware, "watch_power", side_effect=lambda toy, q: alerts.append(q)
        ), self.assertRaisesRegex(RuntimeError, "LOW"):
            f.run(step, StringIO())
        self.assertEqual(f.calls[-3:], [("roll", 0, 20), ("stop", 0), "closed"])

    def test_bad_telemetry(self):
        f = Fixture([(100, raw(0, float("nan")))])
        with self.assertRaisesRegex(ValueError, "telemetry"):
            f.run(lambda *_: self.fail("unusable sensor"), StringIO())
        self.assertNotIn(("roll", 0, 20), f.calls)


def trace(mode="pulse", movement=0, body="A", stamp=100):
    rows = [
        {
            "event": "session",
            "mode": mode,
            "model": "Sphero BOLT",
            "name": "test",
            "address": body,
            "sensors": ["locator"],
        },
        {
            "event": "power",
            "state": "OK",
            "voltage": 3.9,
            "charger": "NOT_CHARGING",
            "allowed": True,
        },
    ]
    for i in range(12):
        dist = max(0, min(i - 3, 3)) * movement / 3
        rows.append(
            {
                "event": "sample",
                "frame": i,
                "host_t": stamp + i / 10,
                "raw": raw(0, 0),
                "sample": {"t": i / 10, "position": [dist, 0], "velocity": [0, 0]},
            }
        )
        if mode == "pulse" and i in (3, 6):
            rows.append(
                {
                    "event": "command",
                    "frame": i,
                    "sent": True,
                    "send_t": stamp + i / 10,
                    "motor": 20 if i == 3 else 0,
                    "heading_degrees": 0,
                    "applied": {"speed": 0.1 if i == 3 else 0},
                }
            )
    if mode == "pulse":
        rows.append({"event": "stop"})
    return rows + [{"event": "finished"}]


class Operation(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        env = patch.dict(os.environ, PANDORA_NEEDS_DB=str(self.root / "test.db"))
        env.start()
        self.addCleanup(env.stop)
        op.local_database.cache_clear()
        self.addCleanup(op.local_database.cache_clear)

    def save(self, name, rows):
        p = self.root / name
        p.write_text("".join(json.dumps(r) + "\n" for r in rows))
        return p

    def test_compare_and_recall(self):
        still = op.review(self.save("still", trace("observe", 0.001)))
        path = self.save("pulse", trace(movement=0.0001))
        pulse = op.review(path)
        self.assertEqual(pulse["previous"], 1)
        self.assertEqual(pulse["threshold_mm"], 4)
        self.assertEqual(pulse["response"], "unverified")
        self.assertNotIn("fit", pulse)
        self.assertGreater(pulse["forecast"]["nominal_mm"], 10)
        self.assertEqual(op.review(path), pulse)
        with needs.database() as db:
            op.rename(db, still["body"], "T1")
            self.assertEqual(needs.get(db, pulse["need"])["state"], "seeking help")
        data = snapshot(path)
        self.assertEqual(data["body"]["nickname"], "T1")
        self.assertNotIn("address", json.dumps(data))
        self.assertEqual(len(data["frames"]), 12)
        other = op.review(self.save("two", trace(body="B", movement=0.025)))
        self.assertEqual(other["previous"], 0)
        self.assertIsNone(other["nickname"])
        self.assertEqual(other["response"], "travel observed")

    def test_predictions_use_prior_trials_only(self):
        first = op.review(self.save("a", trace(movement=0.016)))
        second = op.review(self.save("b", trace(movement=0.017, stamp=110)))
        self.assertEqual(first["forecast"]["prior_trials"], 0)
        self.assertEqual(second["forecast"]["prior_trials"], 1)
        self.assertLess(
            second["forecast"]["error_mm"], second["forecast"]["nominal_error_mm"]
        )
        self.assertEqual(second["forecast"]["scale"], first["fit"])

    def test_unpowered_and_stale(self):
        rows = trace(movement=0.015)
        rows[1].update(state="LOW", allowed=False)
        r = op.summarize(rows)
        op.forecast(r, [])
        self.assertNotIn("fit", r)
        rows[-3]["host_t"] += 1
        self.assertFalse(op.summarize(rows)["fresh"])
        self.assertIsNone(op.summarize(rows)["calibration"])
        self.assertFalse(op.summarize(rows[:2])["fresh"])
