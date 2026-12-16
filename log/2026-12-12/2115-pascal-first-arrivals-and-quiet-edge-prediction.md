## 2026-12-12 21:15 — Pascal first arrivals and quiet edge prediction


python -B -S -m volumes.pascal_probe, saved [384 rows](../../volumes/results/pascal_first16.json). At row 16 half L1 errors for + and - pulses were 0.000897 and 0.000086 at 1/128, 0.18438 and 0.17922 at 1. Both predictions held. Identity delays exact. Present-only edges flat throughout. Independently reset volumes.power_probe.chain() for each of the six pulses at tick zero followed by 16 zeros. All present-only depth 16 raw outputs matched d16 exactly.

Oddity at 1/8192, errors 0.000126 and 0.000114. Negative got worse as amplitude shrank. Perhaps a missing neighbor at zero differs from an undisturbed relay. Compare with a boundary fed by the quiet chain at the same depth and tick. Predict >5x lower half L1 error for the sign-antisymmetric response (positive raw minus negative raw, removing leading even distortion) at 1/8192. If unchanged, look at numerical precision. This is an experimental control requiring a reference.
