## 2026-12-12 23:20 — Pascal director verifies the earlier switch throughout growth


The [prediction](2318-pascal-director-predicts-an-earlier-switch-from.md) held. [Runner](../../volumes/pascal_switch.py) picks the split solely from the 19 reference multipliers, then tests on relay_avg_s3 first arrivals at startup. [Comparison helper](../../volumes/pascal_fresh.py) accepts the saved original schedule responses for reviewed cases. Replays from project root with python -B -S -m volumes.pascal_switch reviewed and python -B -S -m volumes.pascal_switch fresh. Used --out volumes/results/pascal_switch_reviewed32.json and --out volumes/results/pascal_switch_fresh32.json for [reviewed](../../volumes/results/pascal_switch_reviewed32.json) and [fresh](../../volumes/results/pascal_switch_fresh32.json) signed rows.

Use 0.9025540027354295 on excursions entering rows 14-19 and 0.8669169354481738 entering 20-32. The earlier switch removed all 24 previous transient misses. Independent overlap and signed-sum calculations reproduced the old forward and reverse counts and all new scores within 1e-12. Checked all applied factors against their schedule.

| Amplitudes | Missed comparisons | Worst mass difference | Worst Pascal error difference | Worst separation difference |
|---|---:|---:|---:|---:|
| Seven reviewed | 0 / 665 | 4.1545% at row 24 | 0.2927 points | 0.0371 points |
| Fresh 1/32 | 0 / 95 | 3.8258% at row 24 | 0.1011 points | 0.00013 points |
| Fresh 3/8 | 0 / 95 | 2.6976% at row 15 | 0.2919 points | 0.02252 points |

Counts are correlated row checks. This is agreement with a schedule, not accuracy against ideal Pascal or a deployed part. All arms used quiet-reference subtraction and paired matching at row 12. No learning, body or training seeds.

Next Pascal decision. Do the two factors transfer beyond startup? Delay the input by eight quiet ticks with no reset at pulse onset. Compare delayed and startup first arrivals through row 32 at 1/32 and 3/8, checking both schedules and their paired mass, Pascal error and separation at every row. Align quiet histories with the new pulse onset. Establish zero-delay parity first. Leave the two factors frozen.
