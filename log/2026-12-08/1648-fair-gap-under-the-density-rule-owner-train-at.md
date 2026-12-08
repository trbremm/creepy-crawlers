## 2026-12-08 16:48 — Fair gap under the density rule (owner: train at 1x-3x only): design and predictions


**Owner's choice (decision card, 16:47): "Train at 1x to 3x only"**: drop half density from motion training, keep testing it as a known
limit, and retrain the hand-input reference under the same rule so the gap is fair.

**Runs** (`vision/gap.py`, all with density-averaged links, curriculum `CURR=1000` steps at density 1, then density from {1, 2, 3};
3,000 steps; tests at 0.5 / 1 / 2 / 3 with jitter, N = 6, 12, 32, mixed and bar):
- **ref** (`STAGE=ref MS=1,2,3`, seeds 1-3): one ring fed brightness and the hand-made change 4 db (motion v2's input), new under the rule.
- **port** (`STAGE=medulla ARM=port MS=1,2,3 LSEED=2`, medulla seeds 1, 5, 6, 7, as the previous batch): lamina (density school) ->
  medulla with the column relay. The distance-only arm is not rerun (it was weaker in the last batch, 3 of 4, 0.58-0.84).

**Predictions.**
- H1: ref learns in 3 of 3 and lands below its summed version (0.96): 0.90-0.95 at density 1.
- H2: port without half density in training does better than with it: 0.85-0.9 at density 1, all 4 seeds.
- H3: the fair gap (ref minus port, at density 1) is smaller than the old 8 points: 3-7 points.
- H4: half density stays at chance for port and near chance for ref (never trained there now).
