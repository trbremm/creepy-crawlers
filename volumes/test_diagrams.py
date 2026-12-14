"""Replay the same pulse across a fold and a tempting rewrite."""

import unittest
from pathlib import Path

from . import artifacts
from .diagrams import FieldRunner, compile_board, original, parse


def drawing(family):
    return (Path(__file__).parent / "examples" / (family + ".diagram")).read_text()


def traces(spec):
    runner = FieldRunner(compile_board(spec))
    runs = {}
    for pulse in (None, 0, 8):
        if runs:
            runner.reset()
        runs[pulse] = [runner.step({"signal": 0.625 if t == pulse else 0.0})
                       for t in range(24)]
    return runs


def delta(runs, pulse):
    return [a["extra_tick"] - b["extra_tick"]
            for a, b in zip(runs[pulse], runs[None], strict=True)]


class Diagrams(unittest.TestCase):
    def test_references(self):
        for family in ("relay", "fly"):
            spec = parse(drawing(family))
            if family == "fly":
                self.assertEqual(spec, original(family))
            artifact = artifacts.build(spec)
            print(family, "reference ticks per pass",
                  sum(len(c["ticks"]) for c in artifact["payload"]["cases"]))

    def test_fold_and_slide(self):
        text = drawing("relay")
        flat = traces(original("relay"))
        folded = traces(parse(text))
        self.assertEqual(flat, folded)
        moved = traces(parse(text.replace("x~", "x").replace("tip =>", "tip~ =>")))
        eps = 1e-6
        print("quiet tick 0", *(r[None][0]["extra_tick"] for r in (folded, moved)))
        self.assertGreater(abs(moved[None][0]["extra_tick"] - folded[None][0]["extra_tick"]), eps)
        for pulse in (0, 8):
            a, b = (delta(r, pulse) for r in (folded, moved))
            arrivals = [next(i for i, v in enumerate(row) if abs(v) > eps) for row in (a, b)]
            print("pulse", pulse, "arrivals", arrivals, "peak corrected difference",
                  max(abs(x-y) for x, y in zip(a, b)), "at arrival", a[pulse+3], b[pulse+3])
            self.assertEqual(arrivals, [pulse+3]*2)
            self.assertGreater(abs(a[pulse+3] - b[pulse+3]), eps)

    def test_feedback(self):
        spec = parse("fly\npart loop x\nx y~ -> A -> y\ny => out")
        runner = FieldRunner(compile_board(spec))
        first = runner.step({"x": [0.625, 0]})
        runner.step({"x": [0, 0]})
        runner.reset()
        self.assertEqual(first, runner.step({"x": [0.625, 0]}))

    def test_bad_joins(self):
        for line in ("x -> A -> y", "x x -> R -> y", "missing -> R -> y",
                     "y -> R -> y", "x -> R -> x", "x -> R -> y\nx -> R -> y"):
            with self.subTest(line=line), self.assertRaises(ValueError):
                compile_board(parse(f"relay\npart wire x\n{line}\ny => out"))


if __name__ == "__main__":
    unittest.main()
