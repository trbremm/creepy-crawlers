## 2026-12-08 14:05 — Lens screen results: point density alone focuses a flat wave; sharper with size, but the even disc also peaks at the far point


Follows LOG 2026-12-08 14:00 (lens screen: design and predictions; the file is `log/2026-12-08/*lens-volume-screen*`).
`python vision/lens_screen.py` (no training, about 1 minute). Raw: `vision/results/lens_screen.json`, `lens_screen.log`. 24 directions per cell.

| R | points (lens / even) | far-rim error: lens / even | peak / far-rim mean: lens / even | focus share +-20 deg: lens / even |
|---|---|---|---|---|
| 3 | 198 / 133 | **2.4 / 23.3 deg** | **1.38 / 1.04** | 0.33 / 0.23 |
| 4 | 361 / 227 | **1.8 / 18.5** | **1.32 / 1.03** | 0.31 / 0.26 |
| 6 | 758 / 491 | 1.2 / 1.2 | **1.57 / 1.07** | 0.37 / 0.23 |
| 8 | 1,297 / 856 | 0.9 / 0.9 | **1.78 / 1.35** | 0.42 / 0.29 |

**Predictions.** L1 half held: the lens is within 10 deg at every R (0.9-2.4), but the even disc is *also* right from R = 6 (its far rim
is reached last by a flat front bent round the circular edge, so a weak peak sits at the far point too). L2 held: lens contrast grows
1.32 -> 1.78 with R. L3 failed: focus share 0.37 and 0.42 at R = 6, 8 (predicted >= 0.5); the spot is broad.

**Reading.** Point density alone, with one rule that counts neighbours in local spacings, does make a lens: the graded disc gathers a
flat wave into a spot at the far rim, 1.3-1.8 times the rest of the far rim, against a nearly flat far rim (1.03-1.07) for the even disc
up to R = 6. The even disc's right answer at R >= 6 is a weak edge effect, so the "where" alone does not separate them; contrast does.
The spot is broad (about a third of the far-rim energy within +-20 deg). This is a screen of the shape with a hand-built wave rule, as the
sphere screen was, not a trained volume.

**Next.** A trained lens (the volume's learned rule on lens-placed points, task: flat wave in -> one spot at the far rim), against the
even disc, 3 seeds; then the cone (a tapered ribbon as a concentrator).
