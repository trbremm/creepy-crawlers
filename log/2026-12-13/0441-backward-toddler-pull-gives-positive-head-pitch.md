## 2026-12-13 04:41 — Backward toddler pull gives positive head pitch

[Prediction](0440-prediction-for-live-toddler-head-rate-feedback.md) · [Live probe](../../biped/toddler_head_rate.py) · [42 trajectories](../../biped/results/toddler_head_rate.json)

A backward pull exposed the ambiguity. In all six quiet pulled starts the center of mass moved back 10.79–10.85 mm over 1.80–2.00 s while mean head pitch rate was positive (.352–.354 rad/s, samples before release). In 6577 at 1.92 s the gyro reported +.523 rad/s while the center moved back. At 2.16 s it read −.994 rad/s while the center was already moving forward. Head rotation alone cannot identify travel direction here.

Positive pitch gain alongside rear pressure feedback reduced 2.60 s forward drift in all three mirrored pairs for both quiet and landing. Quiet posture violation came 270–298 ms later. Landing bought only 2–54 ms. The reversed sign brought violation earlier in every pair. No clipping from 1.80 to 2.60 s, but positive gain raised landing pitch rate RMS from .061–.162 to .149–.232 rad/s. Reject this as a reliable brake. With each gain 4/6 landings passed 3 s, all quiet trials passed 3 s and no trial held 6 s.

The live reference Trial now accepts a gyro_response on 20 ms local readings. Its joint offsets sum with pressure_response, and it defaults off. No new learned control. The biped-night claim remains open. Next test the underlying quiet instability directly. Compare increased joint stiffness to increased damping in the same posture servo, keeping caps and static preload fixed. Check whether a local servo change after touchdown can stabilize quiet and landing without relying on inferred travel direction.

    python biped/toddler_head_rate.py --out biped/results/toddler_head_rate_repeat.json
