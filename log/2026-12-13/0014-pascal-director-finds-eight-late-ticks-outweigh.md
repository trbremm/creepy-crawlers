## 2026-12-13 00:14 — Pascal director finds eight late ticks outweigh eight early ticks


[Prediction](0013-pascal-director-prediction-for-late-phase-alone.md) held. [Runner](../../volumes/pascal_duration.py) called run with late8=range(96,104), suffix=range(96,385) using python -B -S. Replay with python -B -S -m volumes.pascal_duration --suffix. [Signed traces](../../volumes/results/pascal_suffix32.json). python -B -S -m volumes.check_pascal_duration verified controls, all five interventions and [additivity](../../volumes/check_pascal_duration.py). Fixed relay_avg_s3, delayed input, original schedule, 384 ticks. Late maximum over 96-256 relative to natural response.

| Pulse | Keep 0-7 | Keep 96-103 | Keep 96 onward | Peak lag for suffix |
|---|---:|---:|---:|---:|
| 1/32 | 0.164% | 11.119% | 56.512% | 168 |
| 3/8 | 0.595% | 59.254% | 90.793% | 160 |

Kept odd-lag mass fell from 2.475 to 0.031 and 6.787 to 0.211 when moving the eight ticks later. Total paired magnitude remained unchanged at every input sample. The suffix alone reached over 90% for the stronger pulse even though the first 96 ticks alone fell short. Peak-normalized superposition errors were 27.08% at lag 155 and 66.75% at lag 152 for early plus suffix minus the all-swapped control versus natural. Timing and nonlinearity matter. No unique minimum duration follows. The owner links staggered sampling and perpendicular projections. Test what an observer can read from these signals.
