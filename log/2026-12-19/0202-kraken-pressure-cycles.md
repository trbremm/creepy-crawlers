# Do contradictory cycles heal a mistaken pressure memory?

Prediction before running. Reuse the [pressure tree](0124-kraken-pressure-grove.md) and the [Historian swap witness](../2026-12-17/2157-swap-witness.md) pinned at 8ef0b11d8. Lookup had no direct contradiction lesson. Follow L231 and compare held-out responses outside the cut too. Keep anatomy, priming and feedback clock fixed. Use the three archived 16 by 16 worlds. Flip the teaching sign of the largest bridge every time it appears. Add either 16 truthful distinct cross-cut examples, 16 truthful examples internal to the two components, one crossing example repeated 16 times, or nothing. Hold the same unused probes out throughout. Repeat eight passes after initial training with both forward and reverse presentation of the full augmented list. Match each corrupt run to its clean twin.

I expect distributed crossings to reduce final cross-cut errors more than the other three conditions, with order dependence as leaf pressure saturates. A clean twin failing would implicate the practice schedule. Check for collateral errors within components. Extra examples are selected by an outside evaluator with knowledge of the cut. The learner gets only paired inlet pulses and delayed binary feedback.

## Results

[Chart](../../kraken/results/grove-v1/cycles.svg) and [full checkpoints](../../kraken/results/grove-v1/cycles.json). Over three seeds there were 339 wrong cross-cut predictions and 240 correct internal predictions initially. Every matched clean twin remained perfect on these probes at every checkpoint. The corrupt bridge itself remained wrong in all 24 final runs.

| Extra lessons per pass | Order | Fixed | Newly wrong | Net fixed |
|---|---|---:|---:|---:|
| None | Either | 0 | 0 | 0 |
| 16 internal | Either | 0 | 0 | 0 |
| One crossing 16 times | Either | 14 | 11 | 3 |
| 16 different crossings | Forward | 85 | 69 | 16 |
| 16 different crossings | Reverse | 161 | 85 | 76 |

Distributed evidence helped across the cut, as predicted. It damaged other answers. In seed 47 the net change was zero in both directions. Seed 11 supplied 63 of the 76 net recoveries in reverse. The aggregate forward run actually lost three more answers than it repaired on its first pass. Do not equate correction elsewhere with identifying the unreliable relation.

The original 31 lessons ran first. For each additional pass we appended the extras to those 31, then optionally reversed the entire list. Each condition reuses the same 193 held-out probes per seed by excluding the first 16 archived unseen pairs of each cut status. The common initial clean state matches the archived snapshot after normalizing signed zeros for JSON. Each checkpoint reruns its entire training prefix and restores its state before every probe. Feedback is computed against the corrupted teacher on every exposure to the bridge. This is a fixed synthetic isolated graph. Differences in port coverage, repeated endpoints and timing are still entangled. No live steering claim or new genome.

Run from repository root with the archived grove data on this branch.

    node cajal/grove.mjs kraken/results/grove-v1 cycles
    python cajal/grove_cycles_plot.py

Next isolate block placement from order within each block. Does presenting the truthful crossings before the tree help even if both blocks keep their internal order? Track the two bridge leaves and changing error regions separately.
