## 2026-12-09 10:10 — Normalizer cell results: misses its bar 0/3, but the fly eats 24.8-28.3 at 1x (best yet)


Design and predictions: log/2026-12-09 09:41. Code: `fly/normcell.py` (school), `fly/fly.py` (`NORM=1`, `NORM_PART`, class `NormEye`),
`fly/export_norm.py` (toy). Runs in the cloud container, 1 thread per process.

**School** (`SEED=1..3 [EPS=..] [NAME=..] python fly/normcell.py`, 3,000 steps, ~1.3 min each). Test: 128 x 300-tick sequences x 2 draws per
density. Columns: RMSE to the teacher one tick late / mean output length where |a| > 0.2 / median angle error.

| version | seed | ½x | 1x | 2x | 3x |
|---|---|---|---|---|---|
| v1, EPS .05 (`norm_e05_avg_s*`) | 1 | .64 / .84 / 19° | .23 / .99 / 2.2° | .25 / .99 / 3.0° | .24 / .98 / 3.5° |
| | 2 | .58 / .87 / 20° | .27 / 1.08 / 1.7° | .28 / 1.05 / 2.3° | .29 / 1.04 / 2.7° |
| | 3 | .55 / .71 / 20° | .23 / .98 / 1.9° | .27 / .95 / 4.0° | .27 / .95 / 3.4° |
| v2, EPS .15 (`norm_avg_s*`) | 1 | .52 / .65 / 24° | .18 / .90 / 1.6° | .20 / .90 / 3.8° | .19 / .91 / 2.3° |
| | 2 | .50 / .89 / 23° | .22 / 1.01 / 1.6° | .23 / .96 / 1.9° | .23 / .95 / 2.0° |
| | 3 | .44 / .63 / 12° | .19 / .96 / 1.6° | .22 / .92 / 3.2° | .22 / .91 / 2.4° |

**Bar (RMSE <= .08 at 1x-3x): 0 of 6.** Prediction 1 wrong; prediction 2 (length .9-1.05 for |a| > .2) right. Where the error sits
(v2 s1, 1x): the tick after a jump (.49: the leak ALPHA .5 lets a point move only half way per tick, and a unit arrow that flips must travel
2) and small arrows (|a| .1-.3: output .56 for a target .78; the knee at 0 is too sharp for a smooth tanh map). Held arrows above .6: .075.
The direction is right to 2-4 deg at 1x-3x; ½x fails (12-24 deg), as predicted.

**Fruit fly, eye -> normalizer copy -> board** (`NORM=1 [NORM_PART='norm_e05_avg_s{seed}'] ADDERS=part SEEDS=k MS=1,2,3 WORLDS=10`;
normalizer seed k with eye and adder seed k; raw `fly/results/fly_eval_norm_s*.json`, `fly_eval_norme05_s*.json`). Fruit per 20 s, the same
10 worlds per cell as log 0923:

| density | seed | shelf | eye sleep probe | probe eye + adders | normalizer v2 | **normalizer v1** |
|---|---|---|---|---|---|---|
| 1x | 1 / 2 / 3 | 18.7 / 21.2 / 21.2 | 23.0 / 25.4 / 25.4 | 23.0 / 25.4 / 25.5 | 23.0 / 27.7 / 27.2 | **24.8 / 28.3 / 27.3** |
| 2x | 1 / 2 / 3 | 18.8 / 18.3 / 18.4 | 24.2 / 22.8 / 25.3 | 24.7 / 23.5 / 25.7 | 24.5 / 25.8 / 25.6 | **25.7 / 26.8 / 26.0** |
| 3x | 1 / 2 / 3 | 19.1 / 19.6 / 17.3 | 23.9 / 22.8 / 24.5 | 24.7 / 23.7 / 25.0 | 24.1 / 25.0 / 25.4 | **25.4 / 26.0 / 25.8** |

Crashes: v1 6 in 90 worlds (all seed 2 at 1x), v2 2 (same cell); every other arm 0 at 1x-3x.
- Prediction 3 (within 1 fruit of the probed eye): wrong in the good direction. **v1 beats the probed eye in 9 of 9 cells (+0.8 to +4.0)**,
  and the hand controller (23.7) and the exact-adder perfect-eye board (25.1) in 8 of 9. The sharper knee (v1) flies better than the more
  precise v2: a fruit off to the side gives a short eye arrow, and the normalizer still asks for full speed.
- Prediction 4 (the extra tick costs nothing): holds except seed 2 at 1x (6 crashes, still the most fruit).
- So the bar was the wrong bar for this job: what matters in flight is direction and unit length for real eye arrows (|a| .5-.9), not
  the jumps of the school's random sequences. Logged as "misses its bar, works in flight", like the loom cell.

**Toy.** `docs/fly/`: switch "Eye arrow: normalizer cell / sleep probe / as shelved" (default normalizer, `fly_norm.js`). JS against Python
reference flights (seed 1, 1x, brake off): normalizer within 0.076 mm over 0.6 s, sleep probe within 0.085 mm; no console errors.
**Shelf:** `norm_e05_avg_s1-3` (the flight pick), `norm_avg_s1-3` (v2); both `ready: false` by their bar, with a flight note.
**Next:** the brake with the normalizer (the loom cell was tuned around a short arrow, log 0923 seed 2), a normalizer in front of the
grasshopper's chain and the bug's seek.

**Added: with the landing brake** (`BRAKE=part NORM=1 NORM_PART='norm_e05_avg_s{seed}'`, 1x, 10 worlds per seed; raw
`fly/results/fly_eval_normbrake_s*.json`). Fruit / soft landings per 20 s / mean contact speed: s1 11.5 / 9.5 / 3.8 cm/s, s2 17.0 / **0.7** /
9.0, s3 12.8 / 10.8 / 4.1; 0 crashes (shelf eye: s1 10.4 / 8.2, s2 14.9 / 9.8, s3 11.6 / 9.7). The same as with the sleep probe: seeds 1 and
3 better on both counts, seed 2's loom cell does not brake a full-length arrow. Next school there: re-fit the brake (loom cell or its
wiring) to a unit arrow, not the eye.
