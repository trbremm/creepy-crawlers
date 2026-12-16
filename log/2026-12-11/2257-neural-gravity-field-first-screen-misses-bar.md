## 2026-12-11 22:57 — Neural gravity field first screen misses bar

[Pre-run prediction](2255-prediction-for-scaffold-free-neural-gravity.md). Ran `python biped/gravity_field_school.py --seed N` for N=1,2,3, 800 updates each. One shared density-averaged [F,P,P,F] field cell receives raw hip angle and ideal body-frame gravity and predicts load; no trigonometric product features or learned private readout. The simulator still supplies ideal inputs and fixed-pose labels, so this is not yet a scaffold-free embodied system.

| Seed | RMSE at 1x / 2x / 3x (N m) | Maximum at 1x / 2x / 3x (N m) | bar |
|---|---|---|---|
| 1 | 1.45 / 1.54 / 2.80 | 3.69 / 5.92 / 6.18 | fail |
| 2 | 7.86 / 6.32 / 6.10 | 21.29 / 20.05 / 18.13 | fail |
| 3 | 2.12 / .69 / 1.05 | 3.73 / 3.05 / 3.84 | fail |

The prespecified bar was RMSE <= 1 N m and maximum <= 3 N m at all 1x–3x densities. No start passed. At 0.5x the RMSE was 2.17 / 19.35 / 1.52 N m. One placement per density was tested, and the 128 poses are shared across starts; no untrained controller was connected to a body. The earlier linear geometric-feature predictor was much more accurate, but it does not meet the owner's runtime direction. [Per-start measurements](../../biped/results/gravity_field_s1_20261211.json) · [s2](../../biped/results/gravity_field_s2_20261211.json) · [s3](../../biped/results/gravity_field_s3_20261211.json). A [pre-registered longer run](2256-prediction-for-extended-neural-gravity-school.md) checks whether stopping early explains the miss.

