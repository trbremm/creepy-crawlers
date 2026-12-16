"""No radio. Exercise original weights, transport faults and the run gates."""

import json
import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch, MagicMock

from . import knock as k
from pandora import knock as viewer


def packet(y=0):
    return dict(
        locator=dict(x=0, y=0),
        velocity=dict(x=0, y=0),
        accelerometer=dict(x=0, y=y, z=1),
        attitude=dict(yaw=0, pitch=0, roll=0),
        gyroscope=dict(x=0, y=0, z=0),
    )


class Knock(unittest.TestCase):
    def test_source_and_real_pilot(self):
        self.assertTrue(k.verify().startswith("99e4e9e9"))
        rows = []
        with k.hw.worker(str(k.HERE / "knock.mjs"), "deploy") as step:
            for i in range(251):
                raw = packet(0.24 if i == 105 else 0)
                sample = k.translate(raw, [0, 0], "hungry")
                request = step(sample, i)
                rows.append(
                    dict(tick=i, sample=sample, mind=request["mind"], applied=k.ZERO)
                )
        trial = k.evaluate(rows, 0)
        self.assertTrue(trial["correct"] and trial["split"] and trial["disconnected"])
        self.assertEqual(trial["hits"], 1)
        self.assertFalse(k.evaluate(rows, 180)["correct"])
        self.assertTrue(k.eligible(dict(stage="tap"), dict(trial, passed=True), rows))
        self.assertFalse(
            k.eligible(dict(stage="quiet"), dict(trial, passed=True), rows)
        )

    def test_axes(self):
        data = packet()
        data["locator"]["y"] = 100
        data["velocity"]["x"] = 50
        data["gyroscope"]["z"] = 90
        data["attitude"]["pitch"] = 30
        data["accelerometer"].update(y=-0.5, z=math.sqrt(0.75))
        x = k.translate(data, [0, 0], "fed")
        self.assertAlmostEqual(x["acc"][0], 0)
        self.assertEqual(x["pose"]["pos"], [1, 0])
        self.assertEqual(x["pose"]["velocity"], [0, -0.5])
        self.assertAlmostEqual(x["pose"]["yawRate"], -math.pi / 2)
        data["gyroscope"]["z"] = math.nan
        with self.assertRaises(ValueError):
            k.translate(data, [0, 0], "fed")

    def test_clock(self):
        ticks = [i * 0.02 for i in range(251)]
        self.assertTrue(k.timing(ticks)["passed"])
        for bad in (
            ticks[:-1],
            ticks[:130] + ticks[131:],
            ticks[:10] + ticks[9:],
            ticks[::5],
        ):
            self.assertFalse(k.timing(bad)["passed"])

    def test_blocks(self):
        def event(stage, **extra):
            return dict(stage=stage, passed=True, **extra)

        def gate(stage):
            k.gate(records, stage, 0, "hungry", "single")

        records = [event("rate")] * 2
        with self.assertRaises(ValueError):
            gate("tap")
        records.append(event("rate"))
        gate("tap")
        with self.assertRaises(ValueError):
            gate("neutral")
        records.extend([event("quiet"), event("incidental")])
        records.extend(
            event("tap", angle=angle) for angle in range(0, 360, 90) for _ in range(5)
        )
        gate("neutral")
        with self.assertRaises(ValueError):
            gate("live")
        records.extend(event(name) for name in ("neutral", *k.PROBES))
        gate("live")
        for i in range(10):
            mode = ("hungry", "fed", "fed", "hungry")[i % 4]
            k.gate(records, "live", 0, mode, "single")
            records.append(event("live", mode=mode, pattern="single"))
        self.assertEqual(k.pairs(records), 5)
        with self.assertRaises(ValueError):
            gate("live")
        k.gate(records, "live", 0, "hungry", "quick")

    def test_signed_commands(self):
        pair = dict(left=120, right=-60)
        self.assertEqual(k.allowed_command(dict(stage="tap"), 111, pair), k.ZERO)
        self.assertEqual(
            k.allowed_command(dict(stage="live"), 111, pair), dict(left=30, right=-15)
        )
        with self.assertRaises(ValueError):
            k.allowed_command(dict(stage="live"), 111, dict(left=255, right=254))

    def test_fault_stop(self):
        toy = MagicMock()
        start = dict(stage="neutral", mode="hungry", polarity=1)
        with (
            patch.object(k, "inspect_power", return_value=dict(allowed=True)),
            patch.object(k, "watch_power"),
            patch.object(k.hw, "send_pair") as send,
            patch.object(k.hw, "take", side_effect=TimeoutError),
        ):
            with self.assertRaises(TimeoutError):
                k.stream(toy, start, None, lambda r: None)
            send.assert_called_with(toy, k.ZERO)
            send.reset_mock()
            with patch.object(k, "inspect_power", return_value=dict(allowed=False)):
                with self.assertRaises(ValueError):
                    k.stream(toy, start, None, lambda r: None)
            send.assert_not_called()
            for stage in ("rate", "live"):
                send.reset_mock()
                step = lambda s, i: dict(
                    left=0,
                    right=0,
                    mind={"deaf": {"wheels": [0, 0]}, "hungry": {"pulse": False}},
                )
                with patch.object(
                    k.hw,
                    "take",
                    side_effect=[(0, packet()), (0.04, packet()), TimeoutError],
                ):
                    with self.assertRaises((ValueError, TimeoutError)):
                        k.stream(
                            toy,
                            dict(start, stage=stage),
                            step,
                            lambda r: None,
                            now=lambda: 0,
                        )
                if stage == "rate":
                    send.assert_not_called()
                else:
                    send.assert_called_with(toy, k.ZERO)

    def test_public_replay(self):
        with TemporaryDirectory() as tmp, patch.object(k, "RUNS", Path(tmp)):
            start = dict(
                event="start",
                body="private",
                stage="tap",
                angle=0,
                mode="hungry",
                pattern="single",
            )
            frame = dict(
                event="frame",
                tick=0,
                t=0,
                raw="private",
                sample=k.translate(packet(), [0, 0], "hungry"),
                applied=k.ZERO,
                sent=None,
                mind=dict(hungry=dict(wheels=[0, 0])),
                elapsed=0.001,
            )
            (Path(tmp) / "123.jsonl").write_text(
                json.dumps(start) + "\n" + json.dumps(frame) + "\n{"
            )
            self.assertEqual(viewer.sessions(), ["123"])
            self.assertNotIn("private", json.dumps(viewer.view("123")))
            with self.assertRaises(ValueError):
                viewer.view("../123")
