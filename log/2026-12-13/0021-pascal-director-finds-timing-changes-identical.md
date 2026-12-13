## 2026-12-13 00:21 — Pascal director finds timing changes identical burst amplification


The [prediction](0019-pascal-director-prediction-for-identical-bursts.md) held. Ran python -B -S -m volumes.pascal_move --out volumes/results/pascal_move32.json. Omit --out for replay. [Runner](../../volumes/pascal_move.py), [signed rows](../../volumes/results/pascal_move32.json). Only the identical eight-tick signed excursion from lags 80-87 was applied at either lag 64 or 80. Other excursions were zero. This isolates a time shift relative to the shared evolving quiet history of relay_avg_s3, with the same reference schedule. Offline paired replay.

| Pulse template | Peak at start 64 | Peak at start 80 | Ratio | Lags from each burst |
|---|---:|---:|---:|---|
| 1/32 | 0.020781 | 0.149731 | 7.205 | 100 and 80 |
| 3/8 | 0.206306 | 1.214508 | 5.887 | 32 and 58 |

All maxima were positive and matched across equal relative windows, the previous late window and the full replay. Recomputed per-site half differences and checked zero before onset and peak values to 1e-12. Absolute peaks fell at lags 164 and 160 for the weaker profile, but 96 and 138 for the stronger one. This rules out a simple common peak time across these four replays. Local difference energy fractions 0.99813 and 0.99882, direct parity 1 for both, unchanged by the 16-tick shift. The active quiet history can change amplification even for identical excursions. This does not separate prior relay state from concurrent background input.

Next Pascal decision following the owner's staggering and perpendicularity question. Shift the same isolated bursts by single ticks around 80, using starts 78 through 82. A one-tick delay flips period-two orientation. Keep local phase and compare to exchanging the two entire trial identities as a sign control. Check whether peak magnitudes alternate between adjacent onsets beyond the underlying trend or move smoothly. Read out signed phase and absolute mass separately. A trial exchange negates the paired signal exactly, so it is a symmetry check only.
