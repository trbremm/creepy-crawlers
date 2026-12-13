## 2026-12-13 00:49 — Pascal director reverses gain residual and shifts one peak


[Prediction](0047-pascal-director-prediction-for-reversed-common.md) held for peak magnitude and sign, missed for one peak time. python -B -S -m volumes.pascal_move --reverse-mean --out volumes/results/pascal_reversed32.json. Omit --out to replay. [Runner](../../volumes/pascal_move.py) and [signed traces](../../volumes/results/pascal_reversed32.json). python -B -S -m volumes.check_pascal_reverse verified three peak windows, signed traces, fixed-lag scores and parity. Same two isolated templates and frozen relay_avg_s3. Reversed mean and unchanged difference verified exactly.

| Pulse | Source residual | Centered | Predicted reverse | Measured reverse |
|---|---:|---:|---:|---:|
| 1/32 | +1.5373% | -0.1194% | -1.7760% | -1.7342% |
| 3/8 | +1.2030% | +0.2852% | -0.6326% | -0.6238% |

All signed peaks stayed negative, positive, negative for starts 79, 80, 81. For 1/32 at start 80, mass at 162 minus mass at 160 changed from -0.00010177 to +0.00002170. Peak time shifted to 162 by overtaking a nearly tied neighbor. Retaining lag 160 gave residual -1.7487%. Other peak times stayed fixed. The residual is a small change relative to a rising trend.
