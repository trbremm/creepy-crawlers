## 2026-12-12 10:22 — Prediction for static load on the four toddler supports

Four-limb contact was available before release, but the pose servo commanded
zero torque at its setpoint. Try one statically balanced allocation of
vertical floor reactions. Use the center of mass and the palm/sole contact
positions to split body weight fore and aft. Map those forces to joints with
the contact Jacobians and subtract them from gravity load. Predict the
requested joint torque is within its limit and that a fixed preload added to
the pose servo holds the same quiet window in at least two of three starts.
Check for unintended floor contacts as well as pelvis drop, tilt and missing
support. This fixture uses simulator state to set a one-time torque offset
at the motor port. Retiring it requires a learned or geometric replacement
maintaining support on fresh live starts. If the vertical allocation fails,
it says nothing about alternative distributions with friction or other poses.
