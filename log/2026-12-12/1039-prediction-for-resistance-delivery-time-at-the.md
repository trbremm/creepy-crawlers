## 2026-12-12 10:39 — Prediction for resistance delivery time at the toddler elbow

One physics tick of delayed signed resistance was enough for the isolated
elbow to recover its rhythm at release. The support-pressure sensor was
previously scored at a 20 ms sensory tick, and a frozen field may add
further delay. Test how much delivery time this particular motor task can
accept before wiring a live resistance estimate into it.

Use the same temporary resistance fixture, physics step, calibration and
motor limits. Delay the exact signed load by 2, 10, 20, 40 and 80 ms. The
calibration holds the associated local torque and velocity samples until
that force reading arrives and then updates in order. The motor command
uses the most recently delivered sample with no prediction of later
values. Compare three velocity seeds with physical side swaps. Predict
20 ms preserves at least half the reduction in first-half-second angle
RMSE relative to the 0.04980 rad calibration-only reference. Predict
80 ms is worse than 20 ms in all pairs. Also measure tracking error during
the final second of exposure, since apparent release quality can depend
on the posture on entry.

This is a live isolated movement driven by its own noisy-start trajectory
with diagnostic resistance input. It measures latency for a continuously
sampled exact force fixture. The remaining question is what data an actual
local estimate can supply during unfamiliar contact.
