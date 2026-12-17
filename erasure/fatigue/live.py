"""python -m erasure.fatigue.live hand [--pilot] (repeat with dial)."""
import os
import json
from pathlib import Path
import sys
import time
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "decide"))
import choose as ch

PILOT = "--pilot" in sys.argv
WORLDS = list(range(28600, 28632)) if PILOT else list(range(29100, 29116))
PREFIX = "" if PILOT else "final-"


class Development(ch.FeedbackLatch):
    def step(self, fatigue):
        ref = ch.LATCH_ON + (ch.LATCH_OFF - ch.LATCH_ON) * self.v
        a, b = np.concatenate((fatigue, ref)), np.concatenate((ref, fatigue))
        if not PILOT:
            self.cell.h.zero_()
        self.cell.step(a,b)
        left,right = np.split(self.cell.step(a,b),2)
        self.v = np.clip((.5 if PILOT else self.v) + (2.5 if PILOT else 512)*(left-right),0,1)
        return self.v



class Paired:
    """Independent lanes on the same board. Only the source of held varies."""
    def __init__(self, m):
        n = len(WORLDS)
        player = Development(n, m, np.random.default_rng(451 + int(m*10)), "compare_g4_avg_s2")
        self.arms = [ch.Latch(n), player, ch.NoLatch(n)]
        self.fatigue = []
        self.held = []

    def step(self, f):
        rows = np.split(f, len(self.arms))
        h = [arm.step(v) for arm, v in zip(self.arms, rows)]
        self.fatigue.append(rows[0].copy())
        self.held.append(h[1].copy())
        return np.concatenate(h)


def run(board, m):
    os.environ["LATCH"] = "none"
    brain = ch.Brain(board, 2, m)
    body = ch.WD.Meadow(WORLDS * 3)
    brain.reset(body.W)
    test = brain.latch = Paired(m)
    for _ in range(round(ch.WD.SECS/ch.WD.DT)):
        body.step(*brain.step(body.obs()))
    # Replay hand-lane sensations off-policy for the isolated comparison.
    levels = np.stack(test.fatigue, 1)
    np.save(HERE/f"{PREFIX}{board}-{m:g}.npy", levels)
    scores = body.score()
    results = {}
    for key in ["points", "exhausted_s", "life", "eaten"]:
        hand, candidate, cut = np.split(scores[key], 3)
        results[key] = dict(hand=float(hand.mean()), candidate=float(candidate.mean()),
                            cut=float(cut.mean()), paired_sem=float((candidate-hand).std(ddof=1)/np.sqrt(len(hand))))
    results['activated'] = int((np.stack(test.held).max(axis=0)>.5).sum())
    return results


if __name__ == "__main__":
    board = sys.argv[1]
    assert board in ("hand","dial")
    out = {}
    for m in [1, .5, 2, 3]:
        start = time.time()
        row = out[str(m)] = run(board, m)
        print(board, m, time.time()-start, row["points"], row["exhausted_s"], flush=True)
        (HERE/f"{PREFIX}{board}.json").write_text(json.dumps(out, indent=2)+"\n", encoding="utf8")
