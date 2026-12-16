## 2026-12-12 10:41 — Tripod balances statically and holds transiently at its initialized endpoint

Ran `python biped/toddler_tripod_probe.py --out biped/results/toddler_tripod_20261212.json`. The [prediction](1038-prediction-for-a-static-toddler-tripod-and.md) used the same body and known tuck. Of 432 grid poses, 330 matched the three-contact geometry, 126 admitted nonnegative normal forces, 42 stayed within the motor limits and 39 also met the minimum load per intended support. The static threshold relaxation was unnecessary.

The selected pose had the raised palm 95.5 mm above the floor, with the planted palm adducted in to 8.5 mm from the midline. The projected center of mass was at least 25.1 mm inside the support triangle. The force allocation had 52.0% body weight on the palm, 23.3% on the right rear and 24.7% on the left rear, with negligible free-root residual. The peak static effort was 90.5% of the planted shoulder roll cap. The rear support surfaces were distal thigh and proximal shin, 9.0 and 20.5 mm from the hinge.

The preloaded endpoint confirmed true three-point support for 1.22–1.24 s in all six physically mirrored starts, versus .12 s passive. The sensed planted palm stayed near its predicted normal load through the first .4 s before rising to 64–66% as the raised palm re-contacted. At 1 s the raised palm still had 49–51 mm clearance and the pelvis had tilted by 5–6°. All six posed trials failed the full 3-s stability bar. The recorded motion locates the mismatch in live posture drift rather than inability to set the pose or balance the static wrench.

[Raw trajectory](../../biped/results/toddler_tripod_20261212.json).

