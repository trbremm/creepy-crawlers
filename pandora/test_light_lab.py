"""Offline checks with synthetic motor outputs. No model or robot required."""

import unittest
from unittest.mock import patch

from . import light_lab as lab


class LightLabTests(unittest.TestCase):
    def test_sensor_zero_and_gaps(self):
        for value in (None, float("nan"), -1, True):
            self.assertIsNone(lab.reading({"ambient_light": {"ambient_light": value}}))
        self.assertEqual(lab.reading({"ambient_light": {"ambient_light": 0}}), 0)

    def test_changed_recording_rejected_before_learning(self):
        with patch.object(lab.workbench, "recording", return_value=(None, {}, b"changed")):
            with self.assertRaisesRegex(ValueError, "Changed T1 trace"):
                lab.recorded({"records": [{"id": 8, "digest": "old"}]})

    def test_no_reference_stops_growth(self):
        with self.assertRaisesRegex(ValueError, "still light"):
            lab.execute(None, {"source": {"records": []}}, None)

    def test_frozen_circuit_and_controls(self):
        slots = (6, 12, 24, 30)
        payload = dict(
            table={"live": {s: {"units": s} for s in slots},
                   "cut": {s: {"units": 0} for s in slots}},
            seed=101, baseline=55, programs=lab.programs(),
            plan=dict(first="left turn", strategy="repair", order=lab.GROUPS),
        )
        result = lab.simulate(payload)
        self.assertEqual(result["aliases"], dict(answers=["unknown"] * 2, identical=True))
        self.assertGreater(result["cuts"]["live"]["end"], 0)
        self.assertEqual(result["cuts"]["cut"]["end"], 0)
        frozen = [r["model"] for r in result["runs"]]
        replay = lab.simulate(dict(payload, restore=frozen))
        for row, restored in zip(result["runs"], replay["runs"], strict=True):
            self.assertGreater(row["changed"], 0)
            self.assertEqual(len(row["journal"]), 32)
            self.assertEqual(row["journal"][0]["verdict"]["cause"], "unknown")
            exam = row["exam"]
            self.assertEqual(len(exam["data"]), 96)
            self.assertEqual(exam, restored["exam"])
            self.assertLess(exam["ordinaryMAE"], exam["ordinaryStill"])
            self.assertEqual(exam["removed"], exam["still"])
            for i in range(0, 96, 8):
                # Same pre-motion forecast for ordinary, shadow and blocked trials.
                predictions = {exam["data"][i+j]["expected"] for j in (0, 1, 3)}
                self.assertEqual(len(predictions), 1)

