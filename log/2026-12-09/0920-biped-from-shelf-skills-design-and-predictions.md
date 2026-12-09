## 2026-12-09 09:20 — Biped from shelf skills: design and predictions


Owner (12-09 08:11): "A biped was my first attempt and it was too complex. Now we have the tools". Thread: retry the biped as schools on the shelf.

**Why the 12-01 biped failed (log/2026-12-01.md 14:26, 15:22).** Walker2d-v5, ES on whole controllers: the oscillator volume fell in 0/3 seeds
after 2-3 s; the MLP stayed up but limped or hopped on one leg (3 seeds, 3 different gaits); a 48-weight local reflex nearly stood (1 seed).
"Balance, not rhythm, was the bottleneck." **New finding today:** Walker2d-v5's hip range is -150..0 deg about -y, which only lets a thigh
swing BACK from the torso line (checked by forward kinematics: hip -0.5 rad puts the knee 0.34 m behind the hip). A foot can land ahead of
the body only if the torso first leans back. Every 12-01 controller walked with hips that could not step forward.

**World** (`biped/world.py`): MuJoCo, the same Walker2d body (masses, lengths, gear 100, foot friction 1.9, 2 ms physics), hip range
-45..+120 deg. Fall = torso below 0.8 m or |pitch| > 1 rad. Pushes = a horizontal force on the torso for 0.1 s. Brain tick 2 ms.

**Board** (`biped/board.py`, `biped/brain.py`): every control law is a sum of two terms ("where" gain x error, "how fast" gain x rate
through a half-turn seam), so each law is one component of the shelf arrow adder (`sum_avg_s*`, the fruit fly's part); two laws share one
adder (x and y). Backends: hand (no lag), exact (a + b one tick late), noisy (exact + Gaussian error), part (the shelf adder, density m).
Joint motors are hand physics (as the fly's wing hinge).
- **Stand** = 3 adders: ankles hold the centre of mass over the middle of the feet; torso servo; knees straight; hips deliver the torso torque.
- **Walk** = 4 adders, a SIMBICON-style gait (Yin, Loken & van de Panne 2007): foot placement = A0 + CD d + CV (v - v_cmd) (one adder),
  torso servo, swing hip/knee servos, stance knee, ankles, stance hip = torso - swing hip (a seam). **Hand rule (scaffolding):** the
  stance/swing switch (swing foot touches after TMIN, or TMAX).
- **Gain school** (`biped/gainschool.py`): adders frozen; only the board's ~10-16 wiring gains are learned by ES with noisy exact sums.

**First checks (1 world each, not results):** hand-tuned walk with no lag walks 10 s, 4.9 m, alternating every step (28 steps);
with one tick of lag at 4 ms ticks it fell at 2.7 s, at 2 ms ticks it walks (5.1 m). Shelf adders (s1, 1x) fall at 0.9 s even at 2 ms,
though their open-loop error on the board's own inputs is small (0.005-0.037 arrow RMS, 3 seeds). Standing by hand gains fails
(falls or slides): the ankle sits at the heel, so the feet can only resist a forward fall.

**Predictions** (written before the gain schools run):
1. Stand: the gain school finds gains that stand 8 s with exact sums in >= 3/4 fresh pushed worlds at 100 N, 3/3 seeds; with shelf adders
   at 1x in >= 2/3 adder seeds. 2x-3x density similar; ½x falls (as in the fly).
2. Walk: ES gains walk 10 s with exact sums at commanded 0.4-1.2 m/s in 3/3 seeds, alternating steps (alt ~1.0), well beyond the
   12-01 baselines' gaits; with shelf adders at 1x in >= 2/3. Speed tracking within 0.2 m/s.
3. The hand gait switch will be the weak point under pushes (a fixed TMAX), as the free oscillators were on 12-01.
4. Walk to a target (speed command = adder(target offset, -velocity)): stops within 0.3 m of the target in >= 2/3.
