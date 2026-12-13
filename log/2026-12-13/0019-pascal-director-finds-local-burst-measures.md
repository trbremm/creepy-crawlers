## 2026-12-13 00:19 — Pascal director finds local burst measures saturate


The [fresh timing predictions](0017-pascal-director-prediction-for-fresh-eight-tick.md) held. python -B -S -m volumes.pascal_burst --out volumes/results/pascal_burst32.json. Omit --out to replay. [Runner](../../volumes/pascal_burst.py), [signed results](../../volumes/results/pascal_burst32.json), [check](../../volumes/check_pascal_burst.py) via python -B -S -m volumes.check_pascal_burst. Delayed relay_avg_s3 and reference schedule, one eight-tick interval with natural phase in each run. Mean and magnitude unchanged per site and lag.

| Pulse | Kept ticks from | Kept odd mass | Late peak retained | Peak lag |
|---|---:|---:|---:|---:|
| 1/32 | 64 | 0.4881 | 8.29% | 96 |
| 1/32 | 80 | 0.1365 | 10.65% | 158 |
| 1/32 | 112 | 0.00614 | 8.28% | 174 |
| 3/8 | 64 | 1.9342 | 22.60% | 100 |
| 3/8 | 80 | 0.7420 | 47.90% | 140 |
| 3/8 | 112 | 0.04746 | 49.75% | 164 |

Every late maximum was positive and after the burst began. The first case hit the left edge of the scoring window. Local difference energy 0.9973-0.9994, direct parity 1 throughout. Shifted difference energy 0.580-0.675 and parity 0.650-0.707. All four frozen readers predicted above threshold every time, 4/6 correct, tying the majority baseline. The verifier independently used adjacent cross products and even-minus-odd sums, checked causal prefixes and peak timing. Next repeat an identical burst on quiet backgrounds to test timing alone.
