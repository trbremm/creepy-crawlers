"""Run python cog/doppler_roll.py from root. Observer only, no live pilot."""
import json
import sys
from pathlib import Path

import numpy as np
import torch
from doppler import MATE, design, ear

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "library"))
import twoway as tw

N = 256
SEEDS = (4201, 4202, 4203)
LENGTHS = (1, 3, 5, 7, 11, 15)
# First 14 samples match doppler_counter.py. Change sign after 7 and 35.
TRUTH = np.outer(np.repeat([1, -1, 1], [7, 28, 21]), np.repeat([-1, 1], N//2))


def observations():
    c, w = design("uniform_broad")
    grid = np.linspace(-.06, .06, 601)
    bank = ear(grid[:, None] + MATE, np.ones(len(grid)), c, w, 0,
               np.random.default_rng(0)).astype(float)
    bank /= np.linalg.norm(bank, axis=1, keepdims=True)
    batches = []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        amp = rng.uniform(.3, 1, N)
        votes = []
        for truth in TRUTH:
            shift = -np.log1p(-truth / 343)
            channels = ear(shift[:, None] + MATE, amp, c, w, .02, rng)
            votes.append(np.sign(grid[(channels @ bank.T).argmax(axis=1)]))
        batches.append(votes)
    return np.concatenate(batches, axis=1)


@torch.no_grad()
def replay(part, length, votes):
    width = votes.shape[1]
    tape = tw.Tape(tw.lib.load(part), length, 1., 0, width)
    forward = torch.ones(width, dtype=torch.bool)
    values = torch.tensor(votes * tw.FULL, dtype=torch.float32)
    # Keep signed magnitudes throughout the chain until the final readout.
    return np.stack([tape.step(forward, v)[..., 0].mean(1).numpy() for v in values])


def report(output):
    assert np.isfinite(output).all()
    agreement = np.sign(output.reshape(len(TRUTH), len(SEEDS), N)) * TRUTH[:, None]
    scores = 50 * (1 + agreement.mean(axis=2))
    mean = scores.mean(axis=1)
    recovery = mean[35:]
    return dict(steady=mean[28:35].mean(), original7=mean[13],
                cross=next((i for i, v in enumerate(recovery, 1) if v > 50), None),
                first7=recovery[:7].mean(), per_tick_by_seed=scores.tolist())


def main():
    assert not tw.DN.JIT1
    votes = observations()
    assert np.allclose(np.round(report(votes)["per_tick_by_seed"][6], 2),
                       [72.46, 73.83, 75.39])
    total = votes.cumsum(axis=0)
    rows = {}
    for length in LENGTHS:
        exact = total.copy()
        exact[length:] -= total[:-length]
        rows[length] = {"exact": report(exact)}
        for s in (1, 2, 3):
            part = f"twoway_s{s}"
            rows[length][part] = report(replay(part, length, votes))
        print(length, [(k, round(r["steady"], 1), round(r["original7"], 1),
                        r["cross"], round(r["first7"], 1)) for k, r in rows[length].items()],
              flush=True)
    dest = Path(__file__).with_name("doppler_roll.json")
    dest.write_text(json.dumps(dict(seeds=SEEDS, rows=rows)) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
