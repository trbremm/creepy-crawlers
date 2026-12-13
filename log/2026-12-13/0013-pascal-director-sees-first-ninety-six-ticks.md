## 2026-12-13 00:13 — Pascal director sees first ninety six ticks fall short


The [duration prediction](0011-pascal-director-prediction-for-alternating.md) missed at 96. Ran python -B -S -m volumes.pascal_duration --out volumes/results/pascal_duration32.json. Omit --out for replay. [Runner](../../volumes/pascal_duration.py) and [signed output](../../volumes/results/pascal_duration32.json). Same two delayed cases, original reference, 384 ticks after row 32 first arrival. Kept the natural sequence for the named number of ticks starting at lag 0, then swapped trials at odd row 12 lags. Mean and magnitude preserved per site and tick. Shared causal prefixes and first arrivals matched.

| Pulse | Late peak retained after 8 / 32 / 96 ticks | Lag of peak after 96 ticks | Alternating sum retained after 96 |
|---|---|---:|---:|
| 1/32 | 0.164% / 0.224% / 63.61% | 134 | 47.61% |
| 3/8 | 0.595% / 0.650% / 78.70% | 144 | 57.55% |

For 8 and 32 ticks the maximum sat at the left edge of the 96-256 window. Even after retaining the first 96 ticks, more than 99% of the available odd-lag paired input mass in both cases, neither recovered 90% of the original late peak. The intervening zero-to-96 duration threshold is not resolved.
