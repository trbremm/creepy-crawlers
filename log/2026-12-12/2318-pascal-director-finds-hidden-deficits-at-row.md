## 2026-12-12 23:18 — Pascal director finds hidden deficits at row seventeen


The [prediction](2317-pascal-director-prediction-for-transient.md) held. Ran python -B -S -m volumes.pascal_transient --out volumes/results/pascal_transient32.json. Omit --out for replay. [Scorer](../../volumes/pascal_transient.py), [all deviations and linear predictions](../../volumes/results/pascal_transient32.json). Saved signed fixed first arrivals on relay_avg_s3, no training.

All 35 forward endpoint checks passed but 24 of 630 intermediate checks failed, all mass. Worst mass deficits were 6.693% and 6.651% at row 17 for 1/256 and 1/64, then 5.428% at row 16 for 1/8. Strengths from 0.5 to 1 all stayed within tolerance. Worst forward error and separation differences were 0.562 and 0.0544 percentage points. Reversed controls retained their four endpoint failures and added 152 of 270 intermediate misses. At 1/256 reversal lost 27.29% mass at row 23. The forward cumulative product predicted that weak case within 0.01031 percentage points throughout, reversal within 0.08082.

Minimizing worst cumulative product departure over 18 possible splits chose six then thirteen. Predicted worst 4.161% versus 6.696% at nine then ten. Next verify on frozen relays.
