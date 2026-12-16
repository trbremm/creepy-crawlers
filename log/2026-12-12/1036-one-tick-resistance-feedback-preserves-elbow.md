## 2026-12-12 10:36 — One-tick resistance feedback preserves elbow timing through release

Ran `python biped/toddler_elbow_growth_probe.py --compensate --out biped/results/toddler_elbow_compensated_20261212.json`
on the same three seeds and their mirrored starts. [Prediction](1034-prediction-for-using-sensed-resistance-in-the.md) ·
[Raw runs](../../biped/results/toddler_elbow_compensated_20261212.json).

Routing the one-tick-old resistance to the motor command as well as the
calibration gave 0.00172 rad RMSE for the first half-second after release.
The estimator-only arm measured 0.04980 rad, and unchanged mass measured
0.00150 rad. Every mirrored start passed, and the compensated arm preserved
the original torque efficacy at release. The diagnostic force is supplied
directly by the fixture. The command still follows a fixed reference.
This tests the role of load in maintaining an existing movement, with a
force signal sampled every 2 ms. A contact-driven task needs its own
latency and load-source tests. The earlier attempt wired the same cue to
calibration alone, which protected the estimate while leaving the movement
unsupported.
