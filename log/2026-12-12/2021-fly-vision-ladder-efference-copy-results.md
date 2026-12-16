## 2026-12-12 20:21 — Fly vision ladder: efference copy results, forward and inverse cells pass 3/3, drum board


Follows "Fly vision ladder: efference copy forward and inverse cells, design and predictions" (20:06). Plan `vision/PLAN_flyvision.md`.
Raw: `vision/results/eff_fwd_s{1,2,3}.json`, `eff_inv_s{1,2,3}.json`, `optomotor_f{s}_g{s}.json`, `optomotor_f1_g1_k{0.5,2.0}.json`,
summary `vision/results/flyvision_summary.txt` (`python -B vision/flyvision_summary.py`). Weights `vision/runs/eff_fwd_s*.pt`, `eff_inv_s*.pt`.

**Runs.** `JOB=forward SEED=1,2,3` (1,500 steps, ~75 s each on cloud CPU); `JOB=inverse SEED=s FSEED=s` (1,500 steps, ~3 min);
`FSEED=s GSEED=s python -B vision/optomotor.py` (48 drums, 300 ticks per arm); `K=0.5,2.0` for seed 1.

**Failure first.** With the command joined straight into the cell (`HALF=0`, files `eff_fwd_straight_s*`), 3 of 3 seeds learned only the
mean (loss stuck at the eye's variance, ~0.07; F vs eye corr -0.04 to 0.5). The relay warm start passes a value on with the same sign, and
the eye reports a left turn as a rightward slide. Fix: the input join is a half turn (`port.turn 'half'`, a geometric op). Default now.
A second bug: the first board run fed the cells without the half turn (reflex had the wrong sign); those results are in `vision/results/bad/`.

**Forward cell F** (fresh drums; eye s1 at 1/2/3x and eyes s5, s7 at 2x; cell at 0.5/1/2/3x):
- corr with the eye: 0.73-0.83 everywhere, 3/3 seeds, equal to the 16-tap hand FIR reference (0.74-0.83) within 0.01. No drop at ½x.
- the world's turn in the residual f - F(u): 0.60-0.69 at 1-3x (raw eye 0.45-0.51, FIR 0.64-0.70). At ½x 0.51-0.67.
- own-turn leak in the residual (raw eye 0.59-0.70): seed 1 -0.15..+0.25, seed 2 -0.36..+0.31, seed 3 -0.50..+0.10 over all densities and
  eyes; within |0.15| at 1-2x for seeds 1 and 3 on eye s1, seed 2 0.09-0.14. The SHAPE of the prediction holds at every density (corr)
  but its SIZE shifts with density: too big at ½x (negative leak), too small at 3x.

**Inverse cell G** (in the real drum with the real eye, never through F): eye flow vs wanted flow, best lag:
steps 0.67-0.88 (3/3 seeds, eyes s1 1-3x and s5 2x, cells ½-3x); mimic (replay a pattern the eye saw while the drum turned by itself)
0.56-0.84. Lag 8-11 ticks, not the 6 the school aimed at (the forward cell under-predicts the real lag a little).

**Board** (eye s1 2x, cells 2x; drum turning 0-150, voluntary turns 150-300):

| arm | slip (drum 0.123) s1/s2/s3 | voluntary turn kept s1/s2/s3 | spin when mirrored |
|---|---|---|---|
| no reflex | 0.123 | 1.00 | - |
| reflex, no copy | 0.092 / 0.103 / 0.096 | 0.62 / 0.64 / 0.70 | gain 2.0-3.2 |
| reflex + learned copy | 0.088 / 0.110 / 0.088 | **0.93 / 0.96 / 1.05** | gain 3.0-4.6, slip 0.25-0.40 |
| reflex + FIR copy | 0.092 / 0.134 / 0.089 | 1.06 / 1.17 / 1.07 | 3.0-4.6 |

Other eye densities (1x, 3x) and eye s5: same picture (copy 0.92-1.05 kept, raw 0.62-0.72). K sweep (seed 1): K = 0.5 copy slip 0.098,
kept 0.96; K = 2 oscillates (raw slip 0.120, copy 0.127).

**Against predictions.** F: held and better (no ½x drop on corr; leak bar |0.15| only partly held: size drifts with density). F transfer to
eyes s5/s7: held. G: 3 of 3 >= 0.7 on steps (predicted 2 of 3), except seed 3 at 3x on eye 1x (0.67); mimic lower as predicted.
Board: the von Holst result appears in 3/3 (copy lets the bug turn; without it a third of each turn is lost; upside-down eye runs away).
Steadying is weak in every arm (slip -10..-28%): the loop is ~10 ticks late and the drum changes every 30-60 ticks.

**Toy**: new page `docs/flyvision/` replays `docs/flyvision/traces.json` (exported by `EXPORT=... python vision/optomotor.py`, seed 1),
four arms, three drums; landing button, journal, vision page link.

**Next** (plan): anticipating G or a faster loop for steadying; rung 5 per-column copy (figure from flow); the copy in the flying fly.
