## 2026-12-11 22:20 — Longer reconsideration training still misses the bar

[Pre-run prediction](2218-prediction-for-a-longer-reconsideration-school.md). Ran `python decide/another_way_school.py --seed N --steps 2400 --tag long` for N=1,2,3. Same initialized seed families as the 600-step screen, not three additional independent families.

| Seed | RMSE at 1x / 2x / 3x | Screen bar <= .12 everywhere |
|---|---|---|
| 1 | .1203 / .1539 / .1266 | fail |
| 2 | .1441 / .1617 / .1549 | fail |
| 3 | .1751 / .1783 / .1841 | fail |

The longer run improved some scores but none passed. The predicted screen success did not happen. The fresh-holdout script was not run because no checkpoint qualified for selection, and no reaction was coupled to a live body. The next comparison should examine whether an existing multiplication part or a different geometry gives reliable want-by-evidence interaction before training more steps. This experiment establishes neither that the desire is impossible to school nor that it transfers between creatures. Full per-density data and held checkpoints: `decide/results/another_way_long_s{1,2,3}_20261211.{json,pt}`.

