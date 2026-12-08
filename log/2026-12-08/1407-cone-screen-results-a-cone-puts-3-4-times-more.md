## 2026-12-08 14:07 — Cone screen results: a cone puts 3-4 times more at its tip than a cylinder, but far below ideal horn gain


Follows the cone design entry just before this one. `python vision/cone_screen.py` (no training, about 1 minute).
Raw: `vision/results/cone_screen.json`, `cone_screen.log`.

| shape | points | tip / near-base peak (whole base) | tip peak, centred spot | off-axis spot / centred: 0.4 R0, 0.7 R0 |
|---|---|---|---|---|
| cone R0 = 2, TAU = 0.15 | 357 | **1.20** | **13.6** | 0.74, 0.54 |
| cone R0 = 2, TAU = 0.3 | 414 | 1.16 | 9.8 | 0.83, 0.66 |
| cylinder R0 = 2 | 1,088 | 0.99 | 3.6 | 0.85, 0.73 |
| cone R0 = 3, TAU = 0.15 | 809 | **1.30** | **10.6** | 0.91, 0.70 |
| cone R0 = 3, TAU = 0.3 | 917 | 1.11 | 8.2 | 0.99, 0.76 |
| cylinder R0 = 3 | 2,261 | 1.01 | 3.2 | 1.08, 0.97 |

**Predictions.** C1 held for the sharp cone (+0.21, +0.29 over the cylinder), failed for TAU = 0.3 (+0.17, +0.10). C2 held at both sizes.
C3 partly: spots at 0.4 R0 reach the tip at 0.74-0.99 of the centred spot, at 0.7 R0 only 0.54-0.76 (fails at R0 = 2).

**Reading.** The cone does concentrate by shape: the same spot of input gives **3-4 times the tip signal** of a cylinder (10.6-13.6
against 3.2-3.6), because the cylinder lets the pulse spread out sideways while the cone's walls fold it back to the axis. Measured against
its own near-base peak the gain is small (1.1-1.3; ideal horn theory says about 1 / TAU, 3-7), so much of the energy is reflected by the
taper rather than squeezed through. Spots near the base's rim reach the tip less well than central ones (0.54-0.76), so it gathers best
from the middle of its base, as a real crystalline cone does.

**Next options:** trained lens and cone volumes (the learned rule on these point layouts, against the even disc and the cylinder, 3 seeds);
a smoother taper (an exponential horn reflects less); one cone per ommatidium in front of the eye ring.
