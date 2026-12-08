## 2026-12-08 14:29 — General multiplier: a number-to-angle part for the twist join (design and predictions)

**Owner (project chat):** picked "General multiplier" as the follow-up to LOG 14:20 (not the seeing-bug question). Runs on Roland.

**Idea.** The twist join multiplies: (a, 0) turned by the angle of a unit arrow at angle arccos b gives x = a·b. In LOG 14:20 the angle part learned
one fixed rule (the leg's gain from the steer). A **number-to-angle** part learns the general map b → (b, √(1 − b²)) (the unit arrow whose x is b).
Then any library number can scale any other through a twist join: a general multiplier made of one small trained map and one turn.

**School.** `JOB=nangle python library/school.py`, 3 seeds, 2,000 steps, cell [F(b, 0), P, P], output = the whole arrow of slice 1,
target (b, √(1 − b²)) one tick late; b a slow line (bug/cord.py) or, in half the rows, a sine of period 12–28 (to see if it keeps up with a fast number).
Bar: |cos(output angle) − b| RMSE ≤ 0.05.

**Tests (`library/multtest.py`).**
- Product a·b on the multiplier sequences of LOG 13:20 (a slow line or a swing, b a slow line), through twist + nangle part, against the flat multiplier
  (RMSE 0.36 / 0.38 / 0.10 there). Also the corner |a|, |b| > 0.8.
- Chain a·b·c: two twists in a row, each with its own nangle part (any seeds).
- Leg s2 with its swing through twist + nangle, b = the leg's gain number (computed by hand as in LOG 13:20).

**Predictions.**
- G1. 3 of 3 seeds meet the bar (a smooth monotone map of one number; the angle parts of 14:20 reached 0.05 in 2 of 3).
- G2. Product RMSE ≤ 0.10 for every ready seed, and corner error no worse than 2× overall (the turn does not saturate as tanh units do).
- G3. Chain a·b·c ≤ 0.15 in every pair of ready seeds.
- G4. Leg s2 + general multiplier turns ≥ 0.9 of the teacher with walking ≥ 0.9.
