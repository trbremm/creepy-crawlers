## 2026-12-12 22:03 — Pascal director finds persistent shape differences


[Prediction](2202-pascal-director-prediction-for-persistence.md) partly failed. Ran python -B -S -m volumes.pascal_persistence --out volumes/results/pascal_persistence32.json. [Runner](../../volumes/pascal_persistence.py) and [full rows](../../volumes/results/pascal_persistence32.json). Omit --out for replay. Same frozen relay_avg_s3, first arrivals, original and 9-12 relieved shapes at equal row 12 paired gain, quiet boundary. Pure delay is a geometric control. No animal or training.

| Depth | Separation, delay | Separation, relay | Advantage vs Pascal, relay |
|---|---:|---:|---:|
| 12 | 8.1533% | 8.1533% | 8.1533 points |
| 16 | 5.6230% | 4.2242% | 4.2242 points |
| 24 | 3.8226% | 2.7514% | 1.9589 points |
| 32 | 2.7829% | 2.1229% | 1.4402 points |

The relay retained 76.28% of the delay separation, above the predicted 50% ceiling. The advantage stayed positive through row 32 but varied unevenly. Pascal errors at row 32 were 35.4812% and 34.0410% in the relay versus 4.5516% and 1.7687% in delays. Preserving a difference between two shapes says little about accuracy. Verified all delay excursions by direct binomial convolution, all errors by profile overlap to 1e-12 and rows 12-16 against the previous signed replay.

Next decision for the Pascal director. Does the substantial departure from Pascal depend on growing gain or persist with gain held fixed? Repeat the two matched profiles with a common paired gain reset to 2.9760581152840753 after each row 13-31. Compare row 32 errors and shape separation with these unchanged rows. Treat per-row normalization as a paired offline control.
