## 2026-12-12 21:47 — Prediction: mode maps of loop boards (dial deaths, divergence and alignment on relay chains)


Follow-up to LOG 2026-12-12 21:37 (zeta results, PR 196 merged). Owner 21:45-21:46: "modes of recurrency and harmonics at different
scales must brush past it", "we are not necessarily using the complex plane", "maybe it could answer something about signal divergence
and alignment". Nothing trained. Role: RESEARCHER.

A mode map = every eigenvalue of a board's one-tick linearized map J drawn in the complex plane: distance from the centre = grows (>1) or
fades (<1) per tick; angle = how fast it flickers (0 = steady, pi = flips sign every tick).

### M1. Choice dial: which modes separate surviving from dying ½× rings
Same 72 rings as LOG 21:37. Features fixed before looking (median over the 24 head states unless said):
- F1 holding: number of modes with |lambda| > .8 and |angle| < .3 (slow, steady modes).
- F2 flicker: sum of |lambda| over modes with real part < 0 (sign-flipping modes).
- F3 non-normal amplification: max over t <= 12 of ||J^t||_2 (how much a pattern can grow for a while even when every mode fades).
- F4 drift from the part's own 1× map: distance between the ring's sorted |lambda| profile and the mean profile of the same part at 1×
  (resampled to the same count).
Baselines: rho_max, Z1 (zeta at 1) from LOG 21:37. Selection on the kit's 18 ½× rings; the test is the fresh 18 (seeds 6-11).
Prediction: F2 is the best (Z1's signal came from modes with real part < .5), Spearman with survival <= -.5 on the fresh rings and
beating rho_max's -.58 in magnitude. If no feature beats rho_max on the fresh rings, the mode map adds nothing here and I say so.

### M2. Divergence and alignment on a relay chain
Open relay strips (relay_avg_s1-3, 16 slices, density ½x, 1x, 2x, 3x, cloud seeds 0-5 at ½x, 0-2 above). A pulse (arrow length .8 at
angle phi) enters slice 0 and travels one slice per tick. Measured: arrow length and angle error at slice 15 when the front arrives,
over 8 input angles. Linear prediction from the quiet-state J0: the 2x2 transfer T_d = R_15 J0^t P_0 (arrow in at slice 0 -> arrow out at
slice 15, t = arrival tick): its size predicts the arrival length, its rotation predicts the angle error (alignment).
Predictions: (a) rho(J0) and Z1(J0) do not rank arrival length across rings (|Spearman| < .3), because a travelling pulse is not a mode:
a pure shift has all its eigenvalues at 0 and lives entirely in how the modes lean on each other (non-normality). (b) |T_15| ranks the
measured arrival length with Spearman >= .7. (c) The rotation of T_15 predicts the measured angle error within 10° on >= 80% of rings.
Test: fit nothing; all predictions are parameter-free.

### M3. Growth (Pascal degree elevation): not run. No code for it on main; Codex holds that line.
