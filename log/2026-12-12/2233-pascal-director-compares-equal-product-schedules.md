## 2026-12-12 22:33 — Pascal director compares equal product schedules


[Prediction](2232-pascal-director-prediction-for-one-fixed.md) missed for fixed shape error. Ran python -B -S -m volumes.pascal_order --out volumes/results/pascal_order32.json. Omit --out for replay. [Runner](../../volumes/pascal_order.py), [signed rows](../../volumes/results/pascal_order32.json). First arrivals on frozen relay_avg_s3, quiet boundary. All realized multipliers and products checked to 1e-12, original signed rows replayed within 1e-10.

| Sequence | Pascal errors original / relieved | Separation | Output mass original / relieved |
|---|---|---|---|
| Original | 20.6001% / 18.3391% | 2.3004% | 3.4363 / 3.2724 |
| Fixed 0.8780160362 | 20.1938% / 17.9473% | 2.3136% | 3.6967 / 3.5203 |
| Reverse | 19.4600% / 17.3064% | 2.3130% | 4.0063 / 3.8136 |

The geometric mean passed both final shape checks but increased mass 7.58%, above 5%. Reversal improved both errors beyond the tolerance and increased mass about 16.6%. Next calibrate a fixed coefficient to the original profile's final mass and check the other profile without refitting. Both profiles have been observed before.
