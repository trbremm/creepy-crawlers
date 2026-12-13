## 2026-12-13 05:22 — Recovered toddler holds lateral nudges without planted bias

[Prediction](0520-prediction-for-nudging-the-recovered-toddler.md) · [Probe](../../biped/toddler_return_nudge.py) · [Results](../../biped/results/toddler_return_nudge.json) · [Reference movement](../../biped/toddler_return_reference.py)

In live MuJoCo the recovered toddler held through 12 s on all 36 runs (three fresh jitter seeds × two physical sides × three shove conditions × two planted-arm settings). All retained 236–242 ms of supported clearance and had no clipped commands after 1.4 s. The 100 ms lateral pulse at 4 s was 5% body weight. All four supports remained loaded from pulse onset onward on every trial.

Compared with each matching unpushed trajectory, the reference shifted 1.19–1.24 mm horizontally at peak and 0.14–0.16 mm at 12 s. Both directions passed 6/6. With the planted shoulder offset removed both directions also passed 6/6. Peak displacement rose to 1.25–1.26 mm and residual to 0.18 mm. The lightest patch during or after the shove carried at least 15.4% of weight with the offset and 13.7% without. This small nudge establishes limited robustness. It does not show general balance or isolate all effects of landing geometry. No learned pressure response or gyro feedback drove the body. The joint servo with timed gain changes remains the scaffold.

The reference now exposes movement(planted_bias=False). The original remains the default. Both modes reproduced every saved 20 ms frame of the left-lift 6651 toward-hand test after adding the option. Scores use 2 ms samples. Complete replay frames are stored for 6651 left, with disturbance excerpts for other runs.

Next test whether the same individual can free the opposite hand from the recovered position. Keep the physical state and contacts intact. Compare the simpler bias-free return against the original and a single-lift hold, watching for support loss as joint gains soften before the second attempt.

    python biped/toddler_return_nudge.py --out biped/results/toddler_return_nudge_repeat.json
