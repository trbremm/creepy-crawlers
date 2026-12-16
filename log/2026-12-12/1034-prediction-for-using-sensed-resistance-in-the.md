## 2026-12-12 10:34 — Prediction for using sensed resistance in the elbow command

The preceding benchmark found that identifying a temporary resistance in
the motor calibration kept the internal estimate of inertia correct but
left the action weak while the resistance lasted. Keep the fixture,
calibration and target fixed. Give the motor command the previous tick's
measured signed disturbance so it can compensate, respecting the same
torque limit. The current tick remains hidden until after it acts.
Predict the first half-second RMSE after release falls below 0.01 rad in
all six matched starts and efficacy at release remains within 5% of the
age-invariant arm's. A failure at release points to feedback delay or
authority before considering the learned response. The one-tick sensor
remains an exact diagnostic force reference at the local signed load
port. Retirement requires measured load through actual contact on the
same live task.
