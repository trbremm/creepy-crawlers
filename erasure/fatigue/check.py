"""Run after both development sweeps. Add --development for the earlier gain of 512."""
import sys
import json
from .probe import HERE, ch, school, np
from unittest.mock import patch


def check(seed, m):
    levels = school.synth(64, 300, np.random.default_rng(1285))
    recorded = np.concatenate([np.load(HERE/f"{board}-1.npy")[:,:300] for board in ["hand","dial"]])
    # Low- and high-start lanes exercise holds and both sides of each boundary.
    fixed = np.repeat(np.array([.749,.75,.751,.45,.149,.15,.151,.45])[:,None], 300, 1)
    fixed[:4,:8] = 0
    fixed[4:,:8] = 1
    x = np.concatenate([levels, recorded, fixed])
    expected = school.hand_latch(x)
    rng = np.random.default_rng(451 + int(m*10))
    with patch.object(ch, "Latch", side_effect=AssertionError), patch.object(ch.BitLatch, "comparators", side_effect=AssertionError):
        c = ch.make_latch(f"feedback:compare_g4_avg_s{seed}", len(x), m, rng)
        if "--development" in sys.argv:
            from .live import Development
            c = Development(len(x), m, np.random.default_rng(451 + int(m*10)), f"compare_g4_avg_s{seed}")
        out = np.stack([c.step(v) for v in x.T], 1)
    actual = out > .5
    ok = actual == expected
    grace = np.logical_or.reduce([actual[:,10:] == expected[:,10-i:300-i] for i in range(4)])
    return dict(seed=seed, density=m, fixed_errors=int((~ok[-8:]).sum()),
                syn=float(ok[:64].mean()), recorded=float(ok[64:-8].mean()),
                grace_syn=float(grace[:64].mean()), grace_recorded=float(grace[64:-8].mean()))


if __name__ == "__main__":
    results = []
    for seed in [2,1,3]:
        for m in [.5,1,2,3]:
            results.append(check(seed, m))
            print(results[-1], flush=True)
            (HERE/("isolated.json" if "--development" in sys.argv else "confirmed-isolated.json")).write_text(json.dumps(results, indent=2)+"\n", encoding="utf8")
