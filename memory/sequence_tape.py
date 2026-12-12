"""Probe whether a closed shelf-relay ring preserves a serial 16-bit word.

Writes one word at the join and feeds back the last slice. The phase used to
score later cycles is selected on the first read cycle only, never on the test.
"""
import json
from pathlib import Path
import numpy as np
import torch
import latch

N, PERIOD, CYCLES = 8, 16, 10
RELAYS = ('relay_avg_s2', 'relay_avg_s3', 'relay_dens_norm_s2')
DENSITIES = (0.5, 1.0, 2.0, 3.0)
SEEDS = (11, 29, 47)

@torch.no_grad()
def main():
    rows = []
    for name in RELAYS:
        part = latch.lib.load(name)
        for density in DENSITIES:
            for seed in SEEDS:
                rng = np.random.default_rng(seed)
                word = np.array([-1.] * 8 + [1.] * 8, dtype=np.float32)
                rng.shuffle(word)
                ring = latch.Ring(part, N, density, seed)
                reads = []
                for t in range(PERIOD * (CYCLES + 1)):
                    value = torch.tensor([word[t]]) if t < PERIOD else ring.last().clone()
                    reads.append(float(ring.step(value)[0, -1]))
                cycles = np.asarray(reads[PERIOD:]).reshape(CYCLES, PERIOD)
                # A word can emerge with a phase shift; lock it before later cycles.
                candidates = np.stack([np.roll(word, k) for k in range(PERIOD)])
                phase = int(np.argmax((np.sign(cycles[0])[None, :] == candidates).mean(axis=1)))
                scores = (np.sign(cycles) == candidates[phase]).mean(axis=1)
                rows.append(dict(relay=name, density=density, seed=seed, word=word.tolist(),
                                 phase=phase, scores=scores.tolist(), reads=cycles.tolist()))
                print(name, density, seed, 'first', round(scores[0], 3), 'last', round(scores[-1], 3), flush=True)
    path = Path(__file__).parent / 'results' / 'sequence_tape_20261211.json'
    with path.open('x', encoding='utf-8') as f:
        json.dump(dict(n=N, period=PERIOD, cycles=CYCLES, rows=rows), f, indent=2)

if __name__ == '__main__':
    main()
