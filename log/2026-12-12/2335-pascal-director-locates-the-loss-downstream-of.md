## 2026-12-12 23:35 — Pascal director locates the loss downstream of row twelve


[Prediction](2334-pascal-director-prediction-for-exchanging-quiet.md) held. Ran python -B -S -m volumes.pascal_exchange --out volumes/results/pascal_exchange32.json. Omit --out for replay. [Runner](../../volumes/pascal_exchange.py) and [signed rows](../../volumes/results/pascal_exchange32.json). Original 19-factor reference and frozen relay_avg_s3 with untreated signed row 12 arrivals. A 0 means startup and 8 means eight quiet input ticks. Output values below are paired first-arrival mass at row 32.

| Input pulse | Row 12 delay | Downstream 0 | Downstream 8 |
|---|---|---:|---:|
| 1/32 | 0 | 1.305708 | 0.003586 |
| 1/32 | 8 | 1.305086 | 0.003591 |
| 3/8 | 0 | 3.161127 | 0.038816 |
| 3/8 | 8 | 3.162062 | 0.039611 |

Switching downstream history at fixed signed input removed 98.74-99.73% of first-arrival mass. Exchanging inputs at fixed downstream history changed it by at most 2.05%. The aligned runs reproduced old signed rows within 1e-10. Independently verified gain by signed sums, errors and profile separations by overlap across the delay and exchange datasets to 1e-12. python -B -S -m unittest volumes.test_pascal_director passed both tests. No trained or live claim.

Next Pascal decision. Did later ticks carry the signal? Use the same startup row 12 excursions as an isolated one-tick injection atop both quiet histories, then return that boundary to quiet. Run rows 13-32 with the reference multipliers and synchronized per-tick quiet subtraction through at least 48 ticks after first arrival. Require first-arrival parity with 0@0 and 0@8 above. Inspect peak and timing of sum of absolute per-site paired differences divided by two, keeping signed totals visible to catch cancellation. Extend the window if peaks are still growing. Distinguish this injection from a natural pulse's full row 12 history.
