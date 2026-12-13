## 2026-12-13 00:36 — Pascal director reduces alternating gain by centering


The [centering prediction](0035-pascal-director-prediction-for-centering-the.md) held. python -B -S -m volumes.pascal_move --center --out volumes/results/pascal_center32.json. Omit --out to replay. [Runner](../../volumes/pascal_move.py), [paired traces](../../volumes/results/pascal_center32.json), [checks](../../volumes/check_pascal_center.py) via python -B -S -m volumes.check_pascal_center. Delayed relay_avg_s3 with the same per-tick quiet baseline, original 19 factors and starts 79-81. Every paired input difference stayed exactly fixed while each mean excursion became zero.

| Template | Residual at 80 before | After | Peak lags before and after |
|---|---:|---:|---|
| 1/32 | +1.5373% | -0.1194% | 162,160,160 |
| 3/8 | +1.2030% | +0.2852% | 136,138,140 |

Absolute central residual shrank 92% and 76%. Signal strength still rose monotonically with start time. Signed totals at the peak still followed negative, positive, negative, and the peaks stayed on the same even ticks. This separates the small odd-even gain effect from the stronger changing gain and peak timing in these replays. Independently checked sitewise paired magnitudes and three windows, including lags 0-256 after each start and 96-256 absolute. Tails below 1e-8 of peak. No animal, training or independent-channel claim.

Next Pascal decision. Reverse just the mean excursion while preserving the signed half difference at all sites and ticks. For original inputs p and m use -m and -p. If the odd-even effect is roughly linear in this small common offset, the new residual at 80 should mirror the old one around the centered value for both templates. Compare with zero and original onsets 79-81 before changing downstream wiring. A whole-trial swap alone remains a symmetry control.
