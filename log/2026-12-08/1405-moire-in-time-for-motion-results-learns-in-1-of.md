## 2026-12-08 14:05 — Moire in time for motion: results, learns in 1 of 6 seeds against 2 of 6 for a fixed lag, no gain on slow motion


Follows LOG 2026-12-08 13:23 (moire in time: design and predictions). `ARM=tmoire MOIRE=0 DELAY=0 HOLD0=4 HOLD1=5` and
`ARM=tfixed MOIRE=0 DELAY=0 HOLD0=4 HOLD1=4 OFF1=2`, `python vision/strat.py`, seeds 1-6 (seeds 4-6 added after seeds 1-3 gave one
working seed per arm). Raw: `vision/results/strat_t{moire,fixed}_s*.json`.

| arm | seeds that learned | N = 12 mixed: sign / slow sign / corr | N = 6 | N = 32 |
|---|---|---|---|---|
| tmoire (rhythms 4 and 5: lag sweeps 0-4) | **1 of 6** (s3) | 0.88 / 0.70 / 0.75 | 0.77 / 0.65 | 0.80 / 0.58 |
| tfixed (both every 4, lag 2) | **2 of 6** (s3, s4) | 0.93 / 0.78 / 0.83; 0.88 / 0.68 / 0.73 | 0.86, 0.82 | 0.89, 0.88 |
| flat (no hold, lag 1; LOG 12:31) | 2 of 3 | 0.95 / 0.69-0.81 / 0.88-0.89 | 0.90-0.91 | 0.91-0.93 |

**Odd, and important for every motion arm:** the seeds that fail give *identical* scores across arms (seed 1 in flat, moire, tmoire,
tfixed; seed 2 in tmoire and tfixed): they settle to a constant output whatever the design. Seed 1 starts with a training loss of 12.7
(huge initial gains). So in these arms the seed decides whether anything is learned, and each comparison rests on 1-2 working seeds.

**Predictions.** T1 failed (1 of 6, not 2 of 3). T2 failed: on the one pair that can be compared (seed 3) moire in time is 0.08 *worse*
on slow motion than the fixed lag (0.70 against 0.78). T3: the one working tmoire seed holds from 6 to 32 units within 0.11.

**Reading.** A sweeping lag did not help the volume measure slow motion; it made learning rarer. The plain delayed stratum (flat) is still
the best brightness-only motion eye, and the high-pass input (motion v2, 3 of 3) the most reliable. Both moire ideas I could build for
motion have now failed (in space 0 of 3, in time 1 of 6). Moire as a *read-out* (a fixed layer that magnifies a small shift into a fringe
shift) is the one left untested.
