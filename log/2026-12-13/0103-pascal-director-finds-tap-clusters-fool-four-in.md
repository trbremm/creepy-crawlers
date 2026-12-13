## 2026-12-13 01:03 — Pascal director finds tap clusters fool four in six


[Prediction](0103-pascal-director-prediction-for-four-in-six.md) held. python -B -m volumes.pascal_clusters --out volumes/results/pascal_clusters.json. Omit --out for replay. [Runner](../../volumes/pascal_clusters.py), [signals and alarms](../../volumes/results/pascal_clusters.json). Each arm sees 30 fresh contexts with four matched episodes each. All first alarms independently reproduced by a running count. Calibration and fresh label times only score the output.

| Width and threshold | Steady hits | Gapped hits | Single false alarms | Cluster false alarms | Overall | Median correct lag |
|---|---:|---:|---:|---:|---:|---:|
| 4, frozen .06865 | 19 | 17 | 0 | 0 | 96/120 | 5.5 |
| 6, frozen .06865 | 19 | 18 | 0 | 16 | 81/120 | 4 |
| 4, fit .036 | 21 | 25 | 6 | 0 | 100/120 | 6 |
| 6, fit .058 | 23 | 22 | 0 | 18 | 87/120 | 4 |

Four in six gave some earlier correct alarms but confused tap clusters with persistent touch, including after recalibration. Keep four consecutive for a spatial comparison. Handwritten observers only.
