## 2026-12-12 23:03 — Pascal director recovers weak mass and reserves order test


[Prediction](2302-pascal-director-prediction-for-two-constant.md) held. python -B -S -m volumes.pascal_two known --out volumes/results/pascal_two_known32.json. Omit --out for replay. [Runner](../../volumes/pascal_two.py) passes schedules into [the fresh comparison](../../volumes/pascal_fresh.py) by optional arguments. [All signed rows](../../volumes/results/pascal_two_known32.json). First arrival relay_avg_s3, quiet startup. Reference rows matched prior signed replays to 1e-10. No misses across 20 correlated endpoint checks on known inputs. Weak mass error dropped from about -6.22% to +0.148%. Across all known inputs the largest absolute relative mass difference was 1.491%, shape error difference 0.0194 points and separation difference 0.00585 points.

Next compare fresh amplitudes. Preserve these factors unchanged and reverse their order as a total-product control.
