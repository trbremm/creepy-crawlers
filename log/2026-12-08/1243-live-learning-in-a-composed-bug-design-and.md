## 2026-12-08 12:43 — Live learning in a composed bug: design and predictions (before running)


**Owner (thread):** "Could live learning be part of this with the new volumes?" then "Add that after D is done", "But merge d before". The library (bug D) was merged into main first, as a direct merge commit (7368da0): there is no `gh` on Roland to open a pull request.

**Idea.** The port's code is geometry, so a part that keeps learning while the creature runs can change what it says but not the language.
Its neighbours need no change. Learning is kept inside one part: only its 16 biases (`base`) move.

**Set-up (`library/live.py`).** 4-segment bug: clock + wave invert s2, seek v3 s1, cord relay s1; all 8 legs are **leg s2** (walks straight
like its teacher, turns 37% as much). 20 food worlds of 60 s in a row; the part keeps what it learned from one world to the next. After each world,
the turn test (steer ±0.5, wave period 16, school.leg_walk) with the current biases.
- `frozen`: no learning (control).
- `teacher`: live DAgger. Each tick the reflex rule says what the leg should have done for the input it heard one tick earlier (the port lag).
  One gradient step on the biases through the last update only (LR 0.01, no back-propagation through time).
- `perturb`: no teacher and no gradients (node perturbation). The biases get a random nudge (σ 0.05) for 100 ticks. Reward = forward speed / 0.04 m
  per tick − ½ (turn error)², where turn error = (0.0216 × mean steer down the cord − body turn per tick) / 0.0216 (the teacher's turn per unit
  steer on 4 segments). The nudge is kept in proportion to reward above its running mean (η 0.02).
- 3 seeds for `teacher` and `perturb` (different worlds and noise), 1 for `frozen`.

**Predictions.**
- V1. `teacher`: turn ratio from 0.37 to ≥ 0.7 within 10 worlds in 3 of 3, straight walking kept (≥ 80% of 19.8 m); food per world above
  frozen over the last 5 worlds.
- V2. `perturb`: turn ratio rises in at least 2 of 3, but slowly (< 0.7 after 20 worlds); walking kept. Reward-only learning with 16 knobs and a noisy reward is slow.
- V3. Bias change stays small (norm < 1), so the part stays recognisably itself.
