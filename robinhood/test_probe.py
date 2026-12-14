import json
import unittest

from .probe import HOME, SOURCE, WORLD, experiment, replay


class ProbeTests(unittest.TestCase):
    def test_controls(self):
        for i in range(3):
            p = replay({("a", "b", "c"): {x: 2*x[i]-1 for x in WORLD}})
            self.assertEqual(p["wins"], [int(i == j) for j in range(3)])
            self.assertEqual(p["alarm"]["n"], 8 if i == 2 else 0)
            self.assertEqual(p["all"]["errors"], 0 if i == 1 else 4)
        # A reader can be perfectly stable and always wrong.
        p = replay({("a", "b", "c"): {x: 1-2*x[1] for x in WORLD}})
        self.assertEqual(p["alarm"]["n"], 0)
        self.assertEqual(p["all"], dict(n=8, errors=8, losses=4))

    def test_receipts(self):
        saved = json.loads((HOME / "report.json").read_text())
        self.assertEqual(experiment(), saved)
        for label, panel in saved.items():
            raw = json.loads((SOURCE / label / "raw.json").read_bytes())
            answers = {r["prompt"]: int(r["p1"] > r["p0"]) for r in raw["records"]}
            for row in panel["rows"]:
                names = row["names"].split("/")
                bits = row["bits"]
                def ask(x):
                    lines = [f">>> {n} = {v}" for n, v in zip(names, x)]
                    return answers["\n".join(lines + [f">>> print({names[1]})", ""])]
                guess = ask(bits)
                self.assertEqual(row["answer"], guess)
                self.assertEqual(row["alarm"], guess != ask(bits[:2]+str(1-int(bits[2]))))
                self.assertEqual(row["lost"], str(guess) != bits[1] and bits[0] != bits[2])
            self.assertEqual(panel["alarm"]["n"], 2 * panel["alarm"]["errors"])
