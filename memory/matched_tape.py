"""Measure relay delay and screen matched-period serial words in a closed ring."""
import json
from pathlib import Path
import numpy as np
import torch
import latch

RELAYS = ('relay_avg_s2', 'relay_avg_s3', 'relay_dens_norm_s2')
DENSITIES = (0.5, 1.0, 2.0, 3.0)
SEEDS = (11, 29, 47)
N, CYCLES, WINDOW = 8, 10, 64


def patterns(n):
    # Balanced as closely as possible even when the measured period is odd.
    return {
        'alternating': np.array([1 if i % 2 == 0 else -1 for i in range(n)], dtype=np.float32),
        'two_runs': np.array([1 if i < (n + 1) // 2 else -1 for i in range(n)], dtype=np.float32),
        'four_runs': np.array([1 if (4 * i // n) % 2 == 0 else -1 for i in range(n)], dtype=np.float32),
    }


@torch.no_grad()
def main():
    rows = []
    for name in RELAYS:
        part = latch.lib.load(name)
        for density in DENSITIES:
            for seed in SEEDS:
                probe = latch.Ring(part, N, density, seed)
                impulse = []
                for t in range(WINDOW):
                    impulse.append(float(probe.step(torch.tensor([1. if t == 0 else 0.]))[0, -1]))
                peak = int(np.argmax(impulse))
                if peak == 0 or peak == WINDOW - 1 or impulse[peak] <= 0:
                    raise RuntimeError(f'No interior positive impulse peak: {name} {density} {seed}')
                period = peak + 1
                words = patterns(period)
                batch = np.stack(list(words.values()))
                ring = latch.Ring(part, N, density, seed, B=len(words))
                trace = []
                for t in range(period * (CYCLES + 1)):
                    value = torch.from_numpy(batch[:, t]) if t < period else ring.last().clone()
                    trace.append(ring.step(value)[:, -1].clone().numpy())
                cycles = np.stack(trace)[period:].reshape(CYCLES, period, len(words)).transpose(2, 0, 1)
                for i, (kind, word) in enumerate(words.items()):
                    rotations = np.stack([np.roll(word, k) for k in range(period)])
                    matches = (np.sign(cycles[i])[:, None, :] == rotations[None, :, :]).mean(axis=2)
                    phase = int(np.argmax(matches[0]))
                    rows.append(dict(relay=name, density=density, seed=seed, pattern=kind,
                                     period=period, impulse_peak=impulse[peak], impulse=impulse,
                                     word=word.tolist(), phase=phase,
                                     fixed_scores=matches[:, phase].tolist(),
                                     best_scores=matches.max(axis=1).tolist(), reads=cycles[i].tolist()))
                print(name, density, seed, 'period', period, flush=True)
    path = Path(__file__).parent / 'results' / 'matched_tape_20261211.json'
    with path.open('x', encoding='utf-8') as f:
        json.dump(dict(n=N, cycles=CYCLES, rows=rows), f, indent=2)

if __name__ == '__main__':
    main()
