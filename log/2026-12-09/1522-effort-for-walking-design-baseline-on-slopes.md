## 2026-12-09 15:22 — Effort for walking: design, baseline on slopes and loads, predictions



Thread "Teach walking effort for slopes" (owner 12-09 15:13: "walking and other movements should have an effort training, for slopes and
etc"). Started on the biped (biped/, MuJoCo), the walker where slopes and loads are real physics.

**World changes** (`biped/world.py`): `World(seed, slope=, load=)`. A slope is made by **tilting gravity** (a planar walker on an incline
of angle θ is the same as a flat floor with gravity turned by θ), so heights and the fall test stay in the floor's frame; `slope` may be a
function of the body's x (a ramp from x = 1 m). `load` = extra kg on the torso (whole body 23.7 kg). Defaults give the old world exactly.
`run.episode(..., slope, load, effort)`; `brain.Walk` gets an `effort` hook and knobs `KE_V` (asked speed + KE_V E), `KE_P` (torso lean
P0 + KE_P E), `KE_A` (placement A0 − KE_A E), `KE_F` (stance ankle set point). All 0 by default: old board unchanged.
Note: `run.py`'s old metric called `effort` is the torque energy; the new effort level is called **E**.

**Baseline** (walk gains s3_r2, exact sums, command 0.6 m/s, worlds 900-901; `/tmp` sweeps, numbers here):

| slope (from x=0) | 0 kg | +8 kg |
|---|---|---|
| −8° | 1.16 m/s | 1.77, falls 2/2 by 6 s |
| −4° | .69 | 1.03 |
| 0° | .45 | .56 |
| +4° | **−.63** (walks backward) | −.75 |
| +8° | **−.84** | −1.19 |

On a ramp from x = 1 m it stalls at the foot: +3° −.01, +6° .03 m/s. Hips saturate (|u| = 1) 18% of ticks on the flat, 30-37% at +8°.
The load does not slow it (heavier torso, more momentum); it makes downhill falls.

**Which knob is effort?** Constant offsets switched on only on the ramp (an oracle that knows the slope), worlds 900-901, 0 and 8 kg:
+3°: lean +.35 rad and placement −.15 rad → .56/.49 m/s (0 kg), .71 (8 kg). +6°: best .12-.57 (0 kg), 1.05 (8 kg): marginal.
+8°: nothing climbs (every lean/placement mix walks backward). −4°/−8°: lean back .1-.35 brakes to .6-.8. Asked speed alone (KE_V) and the
ankle set point do not climb. So effort = **lean into it and step shorter**, both ways (negative = brake), and up to about +6° at most.
A plain hand integrator (E ← clip(.97E + .08 e), tick 50 ms) with these knobs mostly made it worse (falls with load, overshoot at the
start); smaller K .03 was neutral. So the law's numbers matter.

**Design (schools, compounding).**
1. *Effort law gain school* (`biped/effort_gains.py`, ES as `gainschool.py`, board frozen): learns the hand law's numbers (LAM, K, KE_P,
   KE_A, KE_V) on random ramps −8..+7° from x = 1 m, loads 0-10 kg on half, commands .3-.8, 12 s, noisy exact sums. Seeds 1-3, 40 gens.
   E is a slow body-layer level (ticks every 50 ms on the mean body speed: the layered biped's "body" layer).
2. *Effort cell* (`biped/effort_cell.py`): a trained FIELD part, layout [F(u), P, P], out = arrow x of slice 1: a slow low-pass of its
   input with unit gain, y ← clip(λ y + (1−λ) u, ±.5), one tick late; λ from step 1. Averaged links, density ½x-3x mixed (field part),
   inputs = piecewise-constant levels with gait-like ripple. This is the trained "effort" memory: it holds how hard the walk has been.
   Control arm with no training: a shelf adder in a loop (a = λ y, b = (1−λ) u), the geometric way.
3. *Board test* on fresh ramps (worlds 950+), loads, commands, at ½x/1x/2x/3x, 3 cell seeds, against no effort and the hand law.

**Predictions.** (a) The gain school finds a law that beats no effort on ramps +3..+6° (forward instead of stalled) and brakes on −8°
in ≥ 2/3 seeds, without more falls on the flat. (b) +8° stays out of reach (body limit). (c) The cell school reaches RMSE < .05 to the
teacher at ½x-3x in ≥ 2/3 seeds (a slow mode is harder than the hold cell, which fades in ~20 ticks; λ ≈ .94 needs ~16). (d) The adder
loop fails: its .02-.05 error is as large as the (1−λ) u step. (e) The cell in the board keeps ≥ 80% of the hand law's gain.
