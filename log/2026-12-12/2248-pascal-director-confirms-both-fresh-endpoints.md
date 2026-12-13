## 2026-12-12 22:48 — Pascal director confirms both fresh endpoints


[Prediction](2247-pascal-director-prediction-for-two-fresh-pulse.md) held. python -B -S -m volumes.pascal_fresh --out volumes/results/pascal_fresh32.json. Omit --out for replay. [Runner](../../volumes/pascal_fresh.py) and [raw profiles with downstream rows](../../volumes/results/pascal_fresh32.json). First arrival relay_avg_s3, 0.8745850996959379 held fixed. No training. Both strengths passed, zero misses across ten correlated endpoint checks.

| Pulse | Mass at 12 | Error differences in points, original / relieved | Relative mass change | Separation change in points |
|---|---:|---|---|---:|
| +/-0.50 | 2.5970 | -0.8711 / -0.8349 | +3.5483% / +3.5288% | +0.0199 |
| +/-0.75 | 2.8481 | -0.9266 / -0.8081 | +3.7009% / +3.6622% | +0.0149 |

The matched input masses are still near the calibration case at 2.9761. In a linear relay the fixed/reference product ratio is 0.9283097122, which would violate the 5% mass criterion. Next try a genuinely weak pulse and restore its row 12 strength while preserving shape.
