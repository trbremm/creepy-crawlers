## 2026-12-08 12:31 — Stratified moire eye for motion: results, moire fails (0 of 3), the equal-pitch two-stratum control learns from brightness alone (2 of 3)


Follows the design and predictions in LOG 2026-12-08 11:53. `ARM=moire|flat SEED=1..3 python vision/strat.py` (3,000 steps, about
33 minutes each, 6 at once on 4 cores). Raw: `vision/results/strat_{moire,flat}_s*.json` and logs.

| arm | seed | final train loss | N = 12 mixed: sign / slow sign / corr | N = 6 | N = 32 |
|---|---|---|---|---|---|
| **moire** (stratum 1: N + 1 slices) | 1 | 0.50 | 0.56 / 0.45 / -0.02 | chance | chance |
| | 2 | 0.36 | 0.44 / 0.55 / 0.04 | chance | chance |
| | 3 | 0.41 | 0.56 / 0.45 / -0.02 | chance | chance |
| **flat control** (stratum 1: N slices, same pitch) | 1 | 0.48 | 0.44 / 0.55 / -0.02 | chance | chance |
| | 2 | 0.13 | **0.95 / 0.69 / 0.89** | 0.91 / 0.74 / 0.81 | 0.91 / 0.68 / 0.84 |
| | 3 | 0.17 | **0.95 / 0.81 / 0.88** | 0.90 / 0.76 / 0.81 | 0.93 / 0.74 / 0.84 |
| *motion v2: one stratum + high-pass input (LOG 12:11)* | 1-3 | 0.11-0.12 | *0.96-0.97 / 0.71-0.78 / 0.91-0.92* | | |

(Loss 0.4-0.5 is the variance of the target: nothing learned.)

**Predictions.** S1 failed: the moire eye learned in 0 of 3 seeds. S2 half held: the equal-pitch control learns (2 of 3), from brightness
alone, but there is no moire gain to compare. S3 moot for moire; the control holds from 6 to 32 units (sign 0.90-0.93).

**Reading.**
1. **The delayed second stratum is what makes a motion detector**, as the classic detector says: one stratum on brightness alone learned
   nothing (v1); two strata, one a tick late, learn in 2 of 3 seeds with no hand-made high-pass input, and generalise to every eye size.
   Slow motion is about as weak as in v2 (0.69-0.81).
2. **Moire, as built here, breaks the very thing a shared local rule needs.** With pitches N and N + 1, each ommatidium has a different
   neighbourhood in the other stratum (aligned at one place, half a slice off at the opposite side). Motion detection needs every place to
   do the same comparison; the beat makes the comparison change round the ring, so one shared rule cannot fit everywhere. The vernier is
   a code for *where* (one fringe per turn), not for *how fast*.
3. **Where moire could still help (not run):** (a) moire as the read-out, not the detector: a fixed geometric layer at pitch N + 1 that
   turns a small shift of the motion part's pattern into a large shift of a fringe, read by the arrow (speed becomes a bearing);
   (b) moire in time: two strata with different natural periods, so their beat frequency tracks speed. Both are one run of 3 seeds each.
