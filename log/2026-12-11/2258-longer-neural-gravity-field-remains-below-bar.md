## 2026-12-11 22:58 — Longer neural gravity field remains below bar

[Pre-run prediction](2256-prediction-for-extended-neural-gravity-school.md). Ran `python biped/gravity_field_school.py --seed N --steps 2400 --tag long` for N=1,2,3. This repeats the same three initialization families, not new independent seeds. No runtime feature calculations were added.

| Seed | RMSE at 1x / 2x / 3x (N m) | Maximum at 1x / 2x / 3x (N m) |
|---|---|---|
| 1 | 1.88 / 1.09 / 1.33 | 3.68 / 4.72 / 3.61 |
| 2 | 6.04 / 5.03 / 4.38 | 17.92 / 15.93 / 15.52 |
| 3 | 1.21 / 1.19 / 1.40 | 3.18 / 3.58 / 3.99 |

None met the predeclared RMSE <= 1 N m and maximum <= 3 N m at all 1x–3x densities. The predicted improvement to a passing screen did not occur. No checkpoint was selected or evaluated on the post-selection holdout; none is a ready shelf part. These outcomes do not show the task is impossible, and no contact-localization, body-state inference, desire or live creature was tested with this field. The first fixed-pose nervous-system component remains open. Next examine the output error across pose and placement and test a different local topology or curriculum with the same direct sensory ports; do not reinstate the hand-coded trigonometric feature network into the animal. [s1](../../biped/results/gravity_field_long_s1_20261211.json) · [s2](../../biped/results/gravity_field_long_s2_20261211.json) · [s3](../../biped/results/gravity_field_long_s3_20261211.json).

