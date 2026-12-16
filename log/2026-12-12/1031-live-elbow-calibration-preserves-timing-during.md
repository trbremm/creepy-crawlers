## 2026-12-12 10:31 — Live elbow calibration preserves timing during local mass growth

Ran `python biped/toddler_elbow_growth_probe.py --out biped/results/toddler_elbow_growth_20261212.json`.
The isolated MuJoCo rig fixes all joints except the two toddler elbows and
disables gravity and contact. Three velocity seeds crossed with growth on
each side and three controller conditions give 18 runs.
[Prediction](1029-prediction-for-carrying-elbow-timing-through.md) ·
[Raw runs](../../biped/results/toddler_elbow_growth_20261212.json).

Equal elbow angle, velocity and torque produced 169.71 rad/s² acceleration
before the mass change and 104.83 rad/s² afterward, a reduction of 38.2%
on both sides. At 1.8× forearm and hand mass and inertia, the familiar
motion's final angle RMSE was 0.09573 rad with calibration frozen and
0.00192 rad with live updates. The unchanged reference scored 0.00152 rad.
All six side-and-seed comparisons met the bar. The two sides matched when
swapped and the three initial velocities converged to virtually the same
motion before the growth window. Each physical update asserted exact
continuity of the simulated angles, velocities, commands and clock.

The recursive fit used only outgoing torque, joint velocity and measured
change in velocity. It began learning in the same simulated movement
before the mass changed. The fitted gains shaped a hand-coded motor
command. This is a feasibility result for local live tuning in the toddler.
Contact, inertial coupling and a changing moment arm can each change
torque effectiveness, so an embodied motor part still needs to learn
which changes should update its calibration.
