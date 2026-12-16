"""From repo root run python cog/doppler_lag.py. No waveform or live body."""
import numpy as np
from doppler import MATE, design, ear

N = 1000
seeds = (1, 2, 3)
for layout in ("uniform_broad", "moire"):
    c, w = design(layout)
    # Observer template bank for a known source. Normalize out loudness.
    shifts = np.linspace(-.06, .06, 601)
    bank = ear(shifts[:, None] + MATE, np.ones(len(shifts)), c, w, 0,
               np.random.default_rng(0)).astype(float)
    bank /= np.linalg.norm(bank, axis=1, keepdims=True)
    for ramp in (False, True):
        results = []
        for seed in seeds:
            rng = np.random.default_rng(seed)
            sign = np.repeat([-1, 1], N)
            amp = rng.uniform(.3, 1, len(sign))
            estimates = []
            for step in (0, 1, 4):
                # Stationary receiver, positive velocity toward it in m/s.
                velocity = sign * (1 + step * ramp)
                shift = -np.log1p(-velocity / 343)
                channels = ear(shift[:, None] + MATE, amp, c, w, .02, rng)
                estimates.append(shifts[(channels @ bank.T).argmax(axis=1)])
            first, second, last = estimates
            def accuracy(delta):
                return 50 * (1 + np.mean(sign * np.sign(delta)))
            results.append([accuracy(first), accuracy(second-first), accuracy(last-first),
                            accuracy(first+second+last)])
        print(layout, 'ramp' if ramp else 'steady', 'rest, lag1, lag4, mean vs rest')
        print(np.round(results, 2), np.round(np.mean(results, axis=0), 2))


