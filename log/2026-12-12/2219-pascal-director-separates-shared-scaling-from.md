## 2026-12-12 22:19 — Pascal director separates shared scaling from individual correction


[Prediction](2218-pascal-director-prediction-for-shared-gain.md) held. Fixed startup first arrivals with relay_avg_s3, quiet boundary, matched profiles at row 12, no animal or training. Ran python -B -S -m volumes.pascal_shared --out volumes/results/pascal_shared32.json. Omit --out for replay. [Runner](../../volumes/pascal_shared.py) uses a multiplier option in [the constant strength experiment](../../volumes/pascal_constant.py). [Signed rows and factors](../../volumes/results/pascal_shared32.json).

| Factors from | Input mass at 32 original / relieved | Pascal error original / relieved | Shape separation |
|---|---|---|---|
| Individual | 2.9761 / 2.9761 | 20.6001% / 19.4341% | 1.2421% |
| Original | 2.9761 / 2.8321 | 20.6001% / 18.3391% | 2.3004% |
| Relieved | 3.1244 / 2.9761 | 21.6602% / 19.4341% | 2.3068% |

Both common schedules exceeded 1.6825%. The extra convergence depended on correcting the shapes separately in this replay. A shared schedule preserved a larger difference while still substantially reducing the error from free growth. Each source reproduced its own signed excursions within 1e-10. Checked all applied ratios. Independently recomputed gains, errors and separations by distribution overlap across both datasets to 1e-12.

Next decision for the Pascal director. Does the order of the 19 multipliers matter? Compare the original shared sequence, its reversal, and a single repeated geometric mean with the same product. Keep both incoming profiles and inspect row 32 shape, mass and separation. This separates total attenuation from its timing and tests whether one constant join can substitute for this hand-supplied sequence.
