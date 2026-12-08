## 2026-12-08 14:06 — Cone screen: does a tapering volume concentrate what enters its base? Design and predictions


**Ask (owner, 13:52 "Cones?"; 14:01 "Yes" to the plan: lens screen, then the cone as a concentrator).**

**Design (`vision/cone_screen.py`, no training).** Slices along z (length 8, gap 0.5); each slice a filled disc of points at even spacing
0.5, radius R(z) shrinking linearly from R0 at the base to TAU R0 at the tip (points thin out toward the tip). Control: a cylinder (R = R0).
Same hand rule as the lens screen (move toward the neighbours' Gaussian-weighted mean; width 0.6 spacings). A short pulse enters the base
(all of it, or a spot of radius 0.6 R0 centred or 0.4 / 0.7 R0 off axis). Scores: gain = tip peak / near-base peak; pooling = tip peak for
an off-axis spot / centred spot. R0 = 2, 3; TAU = 0.15, 0.3.
- **Disclosed:** one debug look first (R0 = 2, TAU = 0.15, whole base): cone gain 1.20, cylinder 0.99. Ideal horn theory says amplitude
  grows like 1 / radius (6.7x here), so the cone already falls far short of that.

**Predictions.**
- C1: the cone's gain beats the cylinder's by at least 0.2 at both sizes.
- C2: the sharper taper (TAU = 0.15) gains more than TAU = 0.3.
- C3: pooling: off-axis spots reach the tip at >= 0.7 of the centred spot (the cone gathers from its whole base).
