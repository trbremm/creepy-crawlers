## 2026-12-12 21:38 — Vision ladder: steadying cell schooled in a dream run by the frozen forward cell, design and predictions


Follows LOG 2026-12-12 21:33 (steadying is late, too small at rest, and wobbles in a still drum). Script `vision/steady.py` (docstring has
the design). Session claude:qrvqbe.

**What.** A steadying cell S, warm-started from the inverse cell G of the same seed, schooled closed-loop in a dream where the frozen forward
cell F stands in for eye + body (drum turn seen as F(u - d/0.4)), the copy is F at another density, and the noise is REAL still-drum eye
wander (bank of 384 traces, sd 0.108, training rngs only). Loss: seen slip while the drum turns + 0.25 (u - c)^2 while it is still. 600 steps,
batch 16, T = 300, cell density per batch 0.5-3x. Seeds 1, 2, 3 (each with its own F and G). Scaffold bar: a hand leaky integrator of -r
(gain a, time constant tau) tuned on dev episodes (rng 31, F seed 1) by slip + wobble + |1 - kept|.

**Test (real drum, fresh episodes rng 5150+, real frozen eye).** Eye s1 at 1/2/3x and s5 at 2x; S at ½/1/2/3x on eye s1 2x. Arms: none,
G (12-12 board), S, hand.

**Predictions.** (1) S slip ratio <= 0.55 at eye s1 2x, cell 2x in 3/3 seeds (G: 0.72 / 0.83 / 0.71 total ratio in the 21:33 run). (2) Still-
drum wobble S < 0.5 x G's (G 0.054-0.098). (3) Voluntary turn kept 0.9-1.1 for S. (4) S within 0.05 of the tuned hand integrator, or better;
I expect the hand one to be at least as good on slip (it is tuned on the real drum, S only dreamt). (5) Mirrored eye still runs away with S
(it should: S trusts the copy's sign). (6) ½x cell: S worse than 2x by <= 0.1. Would change my mind: if S matches G in the real drum but is
good in the dream, the dream (F as world) is the wrong teacher; then school S on the real drum by a learned F gradient path instead.

### Result (schools ~4 min each on cloud CPU; tests ~50 s; `vision/results/steady_test_s{1,2,3}.json`, `steady_hand.json`)

Hand scaffold tuned on dev episodes: best slip with kept 0.85-1.2 at a = 1.5, tau = 1 (a cost that weighted wobble picked the weakest gain,
kept as `best_cost`). A first tuning run had the wrong sign (every gain made slip worse, 1.3-2.1); moved to `results/bad/`.

Real drum, eye s1 2x, cells 2x, fresh episodes (slip = ratio to the drum; signed = share of the drum still sliding at rest; wobble = |own turn|
in a still drum; kept = voluntary turn kept; mirror = spin with the eye mounted mirrored):

| seed | G slip / signed / wobble / kept / mirror | S | hand (a 1.5, tau 1) |
|---|---|---|---|
| 1 | 0.80 / 0.38 / 0.052 / 1.06 / 0.24 | 0.84 / 0.74 / **0.016** / 0.99 / 0.07 | 0.74 / 0.40 / 0.049 / 1.10 |
| 2 | 0.97 / 0.08 / 0.082 / 1.03 / 0.35 | 0.80 / 0.68 / **0.018** / 0.96 / 0.10 | 0.70 / 0.39 / 0.044 / 1.03 |
| 3 | 0.79 / 0.50 / 0.048 / 1.15 / 0.16 | 0.80 / 0.66 / **0.021** / 1.06 / 0.10 | 0.75 / 0.29 / 0.059 / 1.26 |

Over all eyes (s1 1/2/3x, s5 2x) and cell densities (½-3x): slip G 0.64-1.16, S 0.77-0.87, hand 0.55-0.92; wobble G 0.048-0.131, S 0.015-0.038,
hand 0.041-0.084. S at ½x: slip 0.84-0.87, wobble 0.035-0.038 (worst density, still under G's best).

**Against predictions.** (1) slip <= 0.55: **failed** 3/3 (0.80-0.84). (2) wobble < half G's: **held** 3/3 (0.016-0.021 vs 0.048-0.082).
(3) kept 0.9-1.1: held at 2x (0.96-1.06); 0.92-1.24 elsewhere. (4) within 0.05 of the hand integrator: **failed** (hand 0.70-0.75). (5) mirrored
eye runs away with S: only weakly (spin 0.07-0.10 vs G 0.16-0.35) because S has low gain. (6) ½x within 0.1 of 2x: held.

**What it means.** S found the trade-off the eye allows and picked quiet: it learned from the eye's real wander that a large reflex chases
nothing. The limit is below the reflex, in the eye. Probe (`/tmp`, numbers here): the frozen eye s1 2x in a STILL drum reports a steady
false motion per texture, signed mean -0.047 with sd 0.051 across 48 drums (range -0.155 to +0.123); a drum turning at 0.2 gives 0.27. So a
still texture can look like a third of a real turn, and nothing downstream can tell the two apart. With a hand light-adaptation in front of the
eye (input 0.45 + x - LP_10(x)), the texture-dependent part drops to sd 0.017 and the motion signal holds (0.23 vs 0.27), leaving a constant
offset (-0.085, the input sits off the lamina's trained range) that a copy can learn.

**Decision (Director).** Do not tune the reflex further. The next rung is the person's first rung, light adaptation: a lamina school whose
output is zero for a still scene at any brightness and contrast, keeping the motion signal, then re-school the medulla on it (curriculum,
density 1 first, per LOG 12-08 17:27) and re-run F, G, S on the new eye. Bar: still-scene false motion sd across textures <= 0.02 (hand
adaptation 0.017) with signal >= 0.8 of today's, ½x to 3x, 3 seeds; then steadying slip <= 0.6 with wobble <= 0.03. S stays as a lead
(quiet steadying), not a shelf part.
