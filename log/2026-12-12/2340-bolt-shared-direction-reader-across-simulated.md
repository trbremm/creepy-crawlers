## 2026-12-12 23:40 — BOLT shared direction reader across simulated settings

[Prediction](2339-prediction-for-bolt-motion-and-source-separation.md) · [Replay](../../sphero/source-bearing.cjs) · [Scores](../../sphero/results/source-bearing.json)

Run node sphero/source-bearing.cjs > sphero/results/source-bearing.json. Refactored directional-taps.cjs to share the frozen field probe and added a weak transverse response. Both original replay commands (default and --peak) reproduced saved JSON exactly.

Stationary, level, fixed-input simulation. One frozen mix ear (seed 11, placement 716). Each cadence and batch fits one shared nearest-centroid reader on the hidden field at the horizontal peak for aligned bumps and table rocking. World bases 101000, 111000, 121000. First 8 worlds fit response templates, next 8 calibrate source offsets per known setting, last 16 test. Eight correlated bearings per world. A handwritten offline rule reports a side if 75% of calibration offsets agree, else an axis if 75% agree modulo 180 degrees, else unresolved. This choice is per setting, never per tap. No setting inference or motor path.

Forced eight-way side accuracy, percent averaged over three batches (chance 12.5)

| Setting | 20 ms | 100 ms |
|---|---:|---:|
| Direct bump | 100 | 97.1 |
| Aligned table | 93.2 | 79.9 |
| Stable 90 degree shift, recalibrated | 93.2 | 79.9 |
| Same shift, stale aligned calibration | 0 | 0.5 |
| Either polarity | 48.6 | 46.5 |
| Glancing, either 45 degree offset | 50 | 48.6 |
| One horizontal component scaled to 20% | 36.7 | 32.3 |
| Vertical only | 12.5 | 12.5 |

At 20 ms the side rule passed for direct, table and fixed shift. The predicted recovery held. Reversal kept an axis (97.1% correct). Glancing, unequal gain and vertical were unresolved at both cadences. At 100 ms the table rule chose axis twice and side once. Forced scores above include guesses the rule would withhold.

The fixed shift, reversal and glancing conditions deliberately reuse identical sensor traces with changed source labels. They demonstrate ambiguity by construction, without modeling wave transport. Stale calibration gave a side every time at 20 ms and got all 384 wrong. The identical traces cannot reveal that change. Preserve the local response separately. Next compare opposite physical taps at marked table positions before and after rotating the stationary ball, then move it near an edge. Test whether the measured offsets transfer before trusting a source direction.
