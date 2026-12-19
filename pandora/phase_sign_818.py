"""Independent signed-offset audit of the frozen lab 341 detector, issue 818."""
import json
from tempfile import TemporaryDirectory
from unittest.mock import patch
from shutil import copyfile
from . import breadth_phase
from math import pi
from pathlib import Path

from mendel import curved_inquiry
from .breadth_phase import batch, digest, score


def rounded_exam(board, jobs):
    # Diagnostic only. Use the same learned state and alter the measured
    # input precision only in a temporary copy of the exam worker.
    with TemporaryDirectory() as folder:
        root = Path(folder)
        for name in ("pandora/breadth_phase.mjs", "volumes/voice.mjs", "volumes/curved_inquiry.mjs"):
            dest = root / name
            dest.parent.mkdir(exist_ok=True)
            copyfile(breadth_phase.ROOT / name, dest)
        detector = root / "volumes/curved_inquiry.mjs"
        text = detector.read_text(encoding="utf8")
        old = "return (u*u+v*v)/4;"
        assert text.count(old) == 1
        detector.write_text(text.replace(old, "return Math.round((u*u+v*v)/4*1e12)/1e12;"),
                            encoding="utf8")
        with patch.object(breadth_phase, "ROOT", root):
            return batch(board, jobs)


def audit(original):
    seed = original["seed"]
    pair = original["arms"]["pair"]
    board = curved_inquiry.grow(curved_inquiry.crossed(seed, "pair"))
    saved = batch(board, [dict(lessons=12000)])[0]["state"]
    assert digest(saved) == pair["state"]
    # The existing pupil receives two unit phasors. Keep their sum of
    # individual powers at two. Interference power is allowed to change.
    slips = [0, pi / 3, pi / 2, 2 * pi / 3, pi]
    jobs = [dict(saved=saved, slip=sign * slip)
            for slip in slips for sign in (1, -1)]
    replies = batch(board, jobs)
    base = replies[0]["rows"]
    assert score(base, False, False) == pair["scores"]["live"]
    rounded = rounded_exam(board, jobs)
    for i, slip in enumerate(slips):
        rp, rn = [result['rows'] for result in rounded[2*i:2*i+2]]
        pos, neg = [result["rows"] for result in replies[2*i:2*i+2]]
        counts = [score(rows, False, False) for rows in (pos, neg)]
        if slip == pi:
            assert counts[0] == pair["scores"]["slip"]
        print(json.dumps(dict(
            seed=seed, pi_units=slip/pi,
            rounded_differences=[j for j, (a, b) in enumerate(zip(rp, rn, strict=True)) if a != b],
            rounded_useful=[score(rows, False, False)["useful"] for rows in (rp, rn)],
            rounded_changes=[sum(r != b for r, b in zip(rows, raw, strict=True))
                             for rows, raw in ((rp, pos), (rn, neg))],
            useful=[s["useful"] for s in counts],
            correct=[s["correct"] for s in counts],
            flips_vs_base=[sum(r[0] != b[0] for r, b in zip(rows, base, strict=True))
                           for rows in (pos, neg)],
            switches=[s["switch_by_cue"] for s in counts],
            sign_differences=[(j, a, b) for j, (a, b) in enumerate(zip(pos, neg, strict=True))
                              if a != b])))


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "results/2026-12-18/1939-breadth-phase.json"
    for row in json.loads(path.read_bytes()):
        audit(row)
