## 2026-12-12 10:22 — Four contacts alone do not hold the toddler posture

Ran `python biped/toddler_four_support_probe.py --out biped/results/toddler_four_support_20261212.json`
against three seeded starts and their reflections, with and without a
lateral shove, passive and fixed-target servo (24 live episodes).
[Prediction](1020-prediction-for-hands-and-feet-support-in-the.md) ·
[Raw traces](../../biped/results/toddler_four_support_20261212.json).

All four supports carried load at release in every episode. Both controllers
scored 0/3 in the quiet three-second window and 0/6 with lateral shoves.
In quiet trials, passive pelvis drop reached 22.9 cm with 79–82% of
post-settle samples showing four loaded supports. The pose servo reduced
drop to 17.9 cm, with four loaded supports for only 17–18% of samples.
The mirror pairs agreed to the printed precision. A servo maintaining a
joint target has zero output at rest when there is no preload. The next
comparison checks how much motor effort a statically balanced force allocation
would require.
