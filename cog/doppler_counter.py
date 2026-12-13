"""Replay signed pitch evidence through the existing drive counter."""
import sys
from pathlib import Path
import numpy as np
from doppler import MATE, design, ear
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "decide"))
from integrator import Counter, LEVEL

assert LEVEL == "probe"
c, w = design("uniform_broad")
grid = np.linspace(-.06, .06, 601)
bank = ear(grid[:, None] + MATE, np.ones(len(grid)), c, w, 0,
           np.random.default_rng(0)).astype(float)
bank /= np.linalg.norm(bank, axis=1, keepdims=True)
n = 256
direction = np.repeat([-1, 1], n//2)

def score(x, truth):
    return round(50 * (1 + np.mean(np.sign(x) * truth)), 2)

for seed in (1, 2, 3):
    rng = np.random.default_rng(4200 + seed)
    amp = rng.uniform(.3, 1, n)
    counters = [Counter(n, seed=seed, part=f"twoway_s{s}", ns=16, start=.5)
                for s in (1, 2, 3)]
    votes = np.zeros(n)
    print("noise seed, tick, single, exact votes, s1, s2, s3")
    for step in range(1, 15):
        truth = direction if step <= 7 else -direction
        shift = -np.log1p(-truth / 343)
        channels = ear(shift[:, None] + MATE, amp, c, w, .02, rng)
        delta = grid[(channels @ bank.T).argmax(axis=1)]
        votes += np.sign(delta)
        for counter in counters:
            counter.tick(delta > 0, delta != 0)
        if step in (1, 7, 8, 10, 14):
            print(seed, step, score(delta, truth), score(votes, truth),
                  *(score(counter.level() - .5, truth) for counter in counters))
