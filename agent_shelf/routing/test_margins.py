"""Offline tests of the menu probe and its audit trail."""
import json
import tempfile
import unittest
from pathlib import Path

from channel import PAIRS
from collect import HOME, VALUES
from intent import SYSTEMS, operands, questions
import margins as m
import question_cut


class MenuProbe(unittest.TestCase):
    def test_cut(self):
        prompts = [q for _, q, _ in question_cut.unique(None)]
        self.assertEqual(len(prompts), 7)
        self.assertEqual(set(prompts), {question_cut.tail(q) for _, q, _ in m.cases(None)})
        self.assertTrue(all(q.endswith("?") and not any(c.isdigit() for c in q)
                            for q in prompts))

    def test_replay(self):
        for path, report in [
            ("menus1", m.score(HOME / "menus1")),
            ("cross1", m.score_cross(HOME / "cross1")),
            ("cut1", question_cut.replay(HOME / "cut1", HOME / "menus1")),
        ]:
            saved = json.loads((HOME / path / "report.json").read_text())
            self.assertEqual(json.loads(json.dumps(report)), saved)

    def test_design(self):
        self.assertEqual(set(m.NAMES), {"AGM", "AMG", "GAM", "GMA", "MAG", "MGA"})
        self.assertEqual(m.CROSS_SYSTEMS, SYSTEMS[:2])
        old = {tuple(sorted(ab)) for split in VALUES.values() for ab in split + PAIRS}
        old.update(tuple(sorted(operands(q))) for _, q, _ in questions(None))
        rows = list(m.cases(None))
        self.assertEqual(len(rows), 14)
        for i in range(0, 12, 4):
            a, b, c, d = [operands(q) for _, q, _ in rows[i:i+4]]
            self.assertEqual(a, b)
            self.assertEqual(c, d)
            self.assertEqual(a, c[::-1])
            self.assertNotIn(tuple(sorted(a)), old)
        cross = list(m.crossed(None))
        self.assertEqual(len(set(q.split(". ")[1] for _, q, _ in cross)), 1)
        self.assertEqual([target for _, _, target in cross], [21, 16, 21, 16])

    def test_bad_grammar(self):
        key, q, _ = next(m.cases(None))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / f"{key}-0.json"
            record = json.loads((HOME / "menus1" / path.name).read_text())
            record["grammar"] = None
            path.write_text(json.dumps(record))
            with self.assertRaises(ValueError):
                m.read(Path(tmp), key, q, 0)

    def test_constant_and_flip(self):
        rows = [dict(key=label, pair="p", labels=["MAX"] * 6,
                     correct=[label == "MAX"] * 6) for label in ["GAP", "MAX"]]
        summary = m.summarize(rows)
        self.assertEqual(summary["stable_wrong"], ["GAP"])
        self.assertEqual(summary["robust"], [])
        rows[0]["labels"][1] = "GAP"
        rows[0]["correct"][1] = True
        summary = m.summarize(rows)
        self.assertEqual(summary["flips"], ["GAP"])
        self.assertEqual(summary["by_order"]["AMG"]["both"], ["p"])
        self.assertEqual(summary["by_order"]["AMG"]["gained"], ["GAP"])
        self.assertEqual(summary["robust"], [])


if __name__ == "__main__":
    unittest.main()
