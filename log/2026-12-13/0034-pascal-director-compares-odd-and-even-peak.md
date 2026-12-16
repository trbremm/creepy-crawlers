## 2026-12-13 00:34 — Pascal director compares odd and even peak strengths


The [5% prediction](0032-pascal-director-prediction-for-adjacent-burst.md) held but a smaller alternating pattern was visible. Ran python -B -S -m volumes.pascal_move --adjacent --out volumes/results/pascal_adjacent32.json. Reused [lag 80](0021-pascal-director-finds-timing-changes-identical.md). [Runner](../../volumes/pascal_move.py), [signed rows](../../volumes/results/pascal_adjacent32.json), [checks](../../volumes/check_pascal_adjacent.py) via python -B -S -m volumes.check_pascal_adjacent. First 256 ticks after onset plus onset, global and absolute 96-256 windows gave identical maxima. Same quiet histories, frozen relay_avg_s3, isolated paired input.

| Template | Peak mass at 78 through 82 | Absolute peak lags | Neighbor residuals at 79 through 81 |
|---|---|---|---|
| 1/32 | .11638, .12994, .14973, .16736, .19466 | 162,162,160,160,158 | -1.567%, +1.537%, -1.973% |
| 3/8 | 1.03409, 1.11265, 1.21451, 1.29436, 1.39830 | 134,136,138,140,142 | -0.716%, +1.203%, -0.676% |

Every peak fell on an even absolute lag. Peak signed totals flipped with onset parity, positive on even starts. The signed alternating projection relative to onset stayed positive (0.404-0.414 for weak, 0.561-0.689 for strong). Whole-trial exchange negated signed totals and left mass unchanged exactly. The common excursion, measured by absolute sums of paired trial means divided by absolute half differences, is 1.151% and 0.907%. Check whether this small offset accounts for the residual.
