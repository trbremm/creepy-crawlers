## 2026-12-12 23:31 — Directional BOLT tap replay and polarity ambiguity

[Prediction](2329-prediction-for-directional-bolt-taps.md). Ran node sphero/directional-taps.cjs > sphero/results/directional-taps.json. Brought tapear.js and tapear-weights.js from 7d6d8b01 into this checkout, adding optional controlled motion and field observation. Unmodified default path matched 36 Python fixtures from that revision within 4.76e-7. Frozen mix seed 11, 16 directions placement 716. No retraining. Three batches starting at 31000, 41000, 51000, each with 8 calibration and 16 unseen worlds, eight bearings per world. [Scores](../../sphero/results/directional-taps.json).

At 20 / 100 ms, percent correct of eight sides (chance 12.5), raw, field, pooled respectively
- Shell 100 / 98.4, 100 / 98.2, 13.3 / 16.4.
- Floor 71.6 / 81.0, 64.8 / 81.0, 11.7 / 12.8.
- Same floor traces scored with both possible polarities 37.0 / 45.8, 34.5 / 45.6, 12.4 / 12.6. This ceiling is built into the ambiguity. Four-axis accuracy unchanged by construction, raw 74.2 / 94.5, field 53.1 / 83.6.
- Pure vertical at chance everywhere. Shell and polarity predictions held. Surprising floor advantage at the slower cadence. Filter time also changes with cadence.

Next prediction before running: largest total motion may pick the vertical ring instead of the slower horizontal rock. On fresh floor worlds (bases 61000,71000,81000), compare total vs horizontal peak with all else matched. Expect at least 10 percentage points better 20 ms field side accuracy with horizontal selection. Otherwise inspect filter and phase. No inference about physical floors.
