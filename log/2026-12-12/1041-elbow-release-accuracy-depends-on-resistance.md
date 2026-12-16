## 2026-12-12 10:41 — Elbow release accuracy depends on resistance delivery time

Ran `python biped/toddler_elbow_growth_probe.py --latency --out biped/results/toddler_elbow_latency_20261212.json`
for three initial conditions and their mirrored counterparts at five
delays. [Prediction](1039-prediction-for-resistance-delivery-time-at-the.md) ·
[Raw runs](../../biped/results/toddler_elbow_latency_20261212.json).

| Delivered load delay | Final second under resistance, sampled RMSE | First half-second after release, RMSE |
|---|---:|---:|
| 2 ms | .00187 rad | .00172 rad |
| 10 ms | .00528 rad | .00377 rad |
| 20 ms | .01044 rad | .00707 rad |
| 40 ms | .02168 rad | .01460 rad |
| 80 ms | .04746 rad | .03248 rad |

Both predictions held in all six matched comparisons. At 20 ms, the
compensated arm retained about 89% of the immediate release improvement
over the .04980 rad calibration-only reference. The calibration waits for
the aligned force observation before learning from an action. The motor
uses the latest delivered force. This sets a latency budget for the
isolated fixture; it does not measure a sampled or learned touch
transducer in body contact.
