## 2026-12-12 10:29 — Prediction for carrying elbow timing through local mass growth

The toddler's named elbows keep the same angle and normalized motor
coordinates when its hand and forearm get heavier. That map may merge two
states that respond differently to the same motor command. The first
comparison uses the actual toddler arm segments and motor limits, with the
rest of the body pinned, gravity off and no ground contact. Begin with the
same elbow angle, speed and torque before and after the mass change. Predict
the heavier arm's initial acceleration is at least 25% smaller, in either
physical arm. An angle, speed and command readout should therefore carry
recent response history if it needs to keep movement timing as inertia grows.

Run a familiar rhythmic elbow excursion, gradually increasing the forearm
and hand's mass and inertia to 1.8× on one side. Preserve angle, velocity,
motor command, clock and running estimates during each physics update.
Compare unchanging mass, mass change with a fixed action-to-acceleration
calibration, and mass change with a calibration updated during that same
motion from outgoing torque and the observed velocity change. Swap the
physical sides, using three matched initial velocity perturbations.
Predict the tuned elbow reduces final-window angle RMSE by at least 50%
against the frozen calibration in every seed and either physical arm, and
the unchanged elbow stays within 0.02 rad RMSE.

The local acceleration estimate and reference action are handcrafted
diagnostic parts behind the elbow torque port. A learned or geometric
motor part inherits that port and retires the scaffold when it maintains the
timing in the coupled living toddler through new loads using local signals.
This fixture tests live tuning with action changing the next sensation. It
has no learned goal, support contact, adult body, or full nervous system.
