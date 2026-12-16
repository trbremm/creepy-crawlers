## 2026-12-12 23:52 — Pascal director finds a late response with alternating sign


The [full pulse prediction](2349-pascal-director-prediction-for-full-pulse.md) failed. The [extended window prediction](2350-pascal-director-prediction-for-extended-natural.md) held. With the complete signed row 12 history, the delayed response came back much later and alternated sign. Root impulse through 32 rows of frozen relay_avg_s3, untreated, original 19 factors on excursions relative to synchronized quiet at every tick. Clock starts at row 32 first arrival (root tick + 32). Each amplitude combines two opposite pulses by half difference per site. Peak uses the sum of absolute values. Signed total sums before taking any absolute value.

| Pulse | Root onset | First mass | Peak mass | Peak lag | Most negative total at lag |
|---|---:|---:|---:|---:|---|
| 1/32 | 0 | 1.305708 | 1.305708 | 0 | -0.08619 at 213 |
| 1/32 | 8 | 0.003591 | 1.523710 | 154 | -0.20107 at 201 |
| 3/8 | 0 | 3.161127 | 3.161127 | 0 | -0.56323 at 201 |
| 3/8 | 8 | 0.039611 | 2.636330 | 156 | -0.86010 at 193 |

Delayed peaks were 116.7% and 83.4% of startup peaks. The strongest moment is the 3/8 delayed run at lags 155, 156, 157. Signed totals were -0.478, +2.636, -0.498. This is a late oscillatory response. It does not establish a faithful delayed copy of the original pulse. The [isolated one-tick row 12 test](2349-pascal-director-sees-small-peaks-after-two-ticks.md) showed no comparable return. That test also used startup excursions for both onsets, so the full contrast includes a small change in initial profile.

Ran python -B -S -m volumes.pascal_natural with --window 96 (default), 192 and 384, saving [96](../../volumes/results/pascal_natural32.json), [192](../../volumes/results/pascal_natural192_32.json), [384](../../volumes/results/pascal_natural384_32.json) with --out. [Runner](../../volumes/pascal_natural.py) uses reflection symmetry. Signed first arrivals matched full-width prior replays for rows 12-32 within 1e-10. [Verifier](../../volumes/check_pascal_tail.py), python -B -S -m volumes.check_pascal_tail, checked signed sums and absolute differences via maxima, exact earlier-window prefixes, quiet alignment, peaks and tails. The last 16 ticks were below 0.000006% of peak in all four cases. No body or training.

Next decision. Does the frozen six-join switch preserve this late response? Apply the same root pulse histories through the two constants and compare row 32 traces against the original 19 factors through lag 384. Check waveform differences against the reference peak, peak times, signed reversals and any late divergence. Confirm the prior first-arrival match before judging temporal agreement.
