"""Replay the role exchange and compare frozen choices with physical turns."""
import json
import unittest

from wiring_choice import HOME, cases, conflicts, score


class WiringTest(unittest.TestCase):
    def test_candidate_exchange(self):
        from port_roles import run
        measured = run()
        saved = json.loads((HOME/"port-roles.json").read_text())
        for name,candidate in measured.items():
            self.assertEqual(candidate["weights"], saved[name]["weights"])
            for drive,trace in candidate["traces"].items():
                for actual,target in zip(trace,saved[name]["traces"][drive],strict=True):
                    self.assertAlmostEqual(actual,target,delta=1e-10)
            self.assertEqual(candidate["conflict"],name=="original")
            self.assertEqual(candidate["pulse_order"],name=="original")
            self.assertEqual(candidate["reference_failure"] is None,name=="original")
        for drive in ("quiet","equal"):
            self.assertEqual(measured["original"]["traces"][drive],measured["swapped"]["traces"][drive])

    def test_balanced_key(self):
        targets = {k:t for k,_,t in cases(None)}
        self.assertEqual(len(targets),32)
        for key,t in targets.items():
            parts = key.split("-")
            for i in range(1,5):
                other = parts.copy()
                other[i] = str(1-int(parts[i]))
                self.assertEqual(t==targets["-".join(other)],i==1)

    def test_selection(self):
        raw = json.loads((HOME/"wiring-run.json").read_text())
        saved = json.loads((HOME/"wiring-report.json").read_text())
        outputs = conflicts()
        self.assertEqual(score(raw,outputs)["selection"],saved["selection"])
        outputs["original"] = outputs["swapped"]
        with self.assertRaises(ValueError):
            score(raw,outputs)

    def test_components(self):
        from wiring_split import replay
        def data(name):
            return json.loads((HOME/f"split-wire-{name}.json").read_text())
        result = replay(data("role"),data("choice"))
        self.assertEqual(result,data("report"))
        for row in result["joined"].values():
            self.assertEqual(len(row["rows"]),16)
            for key,trial in row["rows"].items():
                role = result["role"][key.rsplit("-",1)[0]]
                self.assertEqual(trial["cancelled"],trial["correct"] and not role["correct"])

    def test_select_by_behavior(self):
        from select_by_test import replay,select
        result = replay()
        saved = json.loads((HOME/"select-by-test.json").read_text())
        self.assertEqual(result["choices"],saved["choices"])
        for board,rows in result["asymmetric"].items():
            for a,b in zip(rows,saved["asymmetric"][board],strict=True):
                for actual,target in zip(a,b,strict=True):
                    self.assertAlmostEqual(actual,target,delta=1e-10)
        equal = [[.25,.25,0,.475]]
        self.assertIsNone(select(0,dict(a=equal,b=equal)))
        original = result["asymmetric"]["original"]
        self.assertEqual(select(1,dict(a=original)),"a")
        self.assertIsNone(select(1,dict(a=original,b=original)))
        self.assertIsNone(select(0,dict(a=original)))
