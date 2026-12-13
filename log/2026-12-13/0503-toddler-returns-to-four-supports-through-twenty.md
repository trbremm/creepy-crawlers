## 2026-12-13 05:03 — Toddler returns to four supports through twenty seconds

[Offline replay](../../biped/results/toddler_return_reference.html) · [Gain prediction](0500-prediction-for-toddler-joint-stiffness-versus.md) · [Gain trials](../../biped/results/toddler_hold_gains.json) · [Long prediction](0501-prediction-for-twenty-seconds-of-toddler.md) · [Fresh trials](../../biped/results/toddler_return_reference.json)

In live MuJoCo, starting from the same tuck and matched through 1.40 s, the controller ramps joint angle gain and velocity damping to multiples of the original values by 1.80 s. Static preload, friction and torque caps are unchanged. The two-stage shoulder landing and planted bias remain. No pressure or gyro feedback drives this movement. Joint position and velocity feed a handwritten servo. The movement is a reference for a future learned reaction.

| Stiffness, damping | Landing held to 6 s | Quiet held to 6 s |
|---|---|---|
| 1×, 1× | 0/6 | 0/6 |
| 2×, 1× | 6/6 | 0/6 |
| 1×, 2× | 0/6 | 0/6 |
| 2×, 2× | 6/6 | 0/6 |
| 4×, 2× | 6/6 | 6/6 |

Three jitter seeds 6601/6603/6607 and physical mirrors per condition. Doubling angle gain was enough for this landing at six seconds. Doubling damping alone was not. We selected 4× and 2× for the longer test because it also held quiet at six seconds.

Fresh 6621/6623/6627 and mirrors lifted either palm 74–76 mm with 238–244 ms supported clearance. All six returned and held through 20 s. The last sample with any intended support at or below 1% weight occurred at 1.244–1.282 s. All four stayed loaded thereafter at 2 ms resolution. There were no extra contacts, posture violations or clipped commands after 1.40 s. Center of mass range on each horizontal axis over the last five seconds stayed below .04 mm. At 20 s the returning palm carried 18.8% of weight, planted palm 24.8%, knees 26.2% and 30.2%. Matched original gains failed 6/6 before six seconds. The claim covers recovery into this asymmetric pose, not a return to the exact original geometry.

Surprise: quiet with the same gain schedule failed 6/6 at 8.312–8.356 s. The next comparison should test the recovered stance under mirrored small disturbances and separate the planted bias from the footprint. A strong result here still would not establish a learned controller or a reusable step.

[Reference parameters](../../biped/toddler_return_reference.json) · [Live reference](../../biped/toddler_return_reference.py) · [Servo](../../biped/toddler_weight_shift.py)

    python biped/toddler_hold_gains.py --out biped/results/toddler_hold_gains_repeat.json
    python biped/toddler_return_reference.py --out biped/results/toddler_return_reference_repeat.json
