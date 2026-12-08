## 2026-12-08 14:16 — Exponential cone results: more at the tip in 4 of 4 shapes, but gain over its base mixed


`TAPER=exp python vision/cone_screen.py` (no training). Raw: `vision/results/cone_screen_exp.json`, `cone_screen_exp.log`.
Compared with the linear cone (`cone_screen.json`); same tip and base radii; cylinder unchanged (3.6 / 3.2).

| shape | tip peak, centred spot: exp / linear | tip / near-base peak, whole base: exp / linear | off-axis 0.4, 0.7 R0 (exp) |
|---|---|---|---|
| R0 = 2, TAU = 0.15 | **21.4** / 13.6 | **1.53** / 1.20 | 0.82, 0.67 |
| R0 = 2, TAU = 0.3 | 11.8 / 9.8 | 1.16 / 1.16 | 0.80, 0.64 |
| R0 = 3, TAU = 0.15 | 14.0 / 10.6 | 1.12 / **1.30** | 0.93, 0.72 |
| R0 = 3, TAU = 0.3 | 9.8 / 8.2 | 1.13 / 1.11 | 1.00, 0.76 |

**Predictions.** E1 half: the exponential cone gains more over its base at R0 = 2 (1.53 against 1.20) but less at R0 = 3 (1.12 against
1.30); at TAU = 0.3 they tie. E2 held: all below 2 (ideal 3-7). E3 held in 4 of 4: the tip gets 1.2-1.6 times the linear cone's signal
for the same input, and 3-6 times the cylinder's.

**Reading.** The smoother taper puts more at the tip every time (best: 21.4, six times the cylinder), so the exponential cone is the better
component. But it does not fix the reflection problem: measured against its own base the gain stays 1.1-1.5, far from a horn's 3-7. The
cause is the scale: the pulse is about as long as the whole cone (8 units), so no taper here is "slow" compared with the wave. A longer
cone, or a shorter pulse with denser points, would be the test of that. Kept as a shape component in PARTS.md (exponential taper preferred).
