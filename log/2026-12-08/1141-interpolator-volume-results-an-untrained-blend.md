## 2026-12-08 11:41 — Interpolator volume results: an untrained blend between parts makes joins worse


Follows LOG 2026-12-08 11:40. Run: `CODE=dip python ribbon/interp.py`. Output: `ribbon/results/interp_pairs_dip.json`, log `ribbon/results/logs/interp_pairs_dip.log`. 20 ordered pairs of the 5 learned `dip` parts, 6 + k bridge slices + 6, 32 sequences, no port.

| bridge slices k | phase-free (of 20) | strict | same job: pf (of 8) / tail amp | mixed jobs: pf (of 12) / tail amp |
|---|---|---|---|---|
| 0 (direct) | 11 | 10 | 3 / 0.44 | 8 / 0.88 |
| 2 | 3 | 2 | 3 / 0.41 | 0 / 0.10 |
| 4 | 1 | 0 | 1 / 0.42 | 0 / 0.01 |

(The direct row, 11 of 20, differs from 13 of 20 in LOG 10:19, which used the boards script's pairs with another random generator; same parts.)

**Predictions.** I1 **failed**: the bridge hurts (1–3 of 20, against 11 direct). I2 held: mixed-job pairs lose everything with a bridge (0 of 12, tail amplitude 0.01–0.10). Blending a part that passes the wave with one that flips it gives slices that do neither.

**Reading.**
- An untrained in-between slice is not a part. A blend of two working parameter sets is not itself a working set: the parts sit in different, unrelated places in parameter space (different seeds, different point layouts), and the straight line between them crosses ground where nothing works.
- An interpolator would have to be trained, which is translation again (one per pair).
- No interpolator volume exists in the repo. The nearest is the pixel-art in-betweening school (`sprite/`, 12-05), which ROADMAP lists as not committed.
