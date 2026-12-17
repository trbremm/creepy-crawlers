"""From repo root: python -m erasure.fatigue.probe."""
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "decide"))
import choose as ch
import latch_school as school


def probe(kind, levels, m):
    if kind == "pilot":
        from . import live
        live.PILOT = True
        c = live.Development(len(levels), m, np.random.default_rng(451+int(10*m)), "compare_g4_avg_s2")
    else:
        c = ch.make_latch(kind, len(levels), m, np.random.default_rng(451+int(10*m)))
    actual = np.stack([c.step(v) for v in levels.T], 1)
    target = school.hand_latch(levels)
    correct = actual[:,10:] > .5
    score = np.logical_or.reduce([correct == (target[:,10-i:levels.shape[1]-i] > .5) for i in range(4)])
    return dict(raw=float((correct == target[:,10:]).mean()), grace=float(score.mean()),
                settled=actual[-8:, -1].tolist())


if __name__ == "__main__":
    controls = np.repeat(np.array([.749,.75,.751,.45,.149,.15,.151,.45])[:,None], 300, 1)
    controls[:4,:8] = 0
    controls[4:,:8] = 1
    levels = np.concatenate([school.synth(64, 300, np.random.default_rng(1285)),
                             *(np.load(HERE/f"{board}-1.npy")[:,:300] for board in ["hand","dial"]),
                             controls])
    result = {}
    for kind in ["pilot", "cmp:compare_g4_avg_s2", "feedback:compare_g4_avg_s2"]:
        result[kind] = probe(kind, levels, 1)
        print(kind, result[kind], flush=True)
    (HERE/"probe.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf8")
