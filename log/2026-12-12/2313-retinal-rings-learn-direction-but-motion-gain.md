## 2026-12-12 23:13 — Retinal rings learn direction but motion gain depends on contrast

[Prediction](2311-prediction-for-retinal-motion-from-staggered.md) and [reproduction](../../fly/rhythm_handoff/shift/README.md). Lead, awaiting independent verification.

Two shared neural encoders learned from future light with a geometric temporal comparison. The signed displacement port uses only trained filters and oriented products, with no geometric solver. Reflection and reversal signs come from the architecture. On 4,096 synthetic triplets per seed the sign was correct throughout and next-frame squared error was 32.7%, 32.6%, 32.7% of zero motion.

| RMS bearing error in degrees | Straight | Geometric | Learned 1 | Learned 2 | Learned 3 |
|---|---:|---:|---:|---:|---:|
| Six old trajectories, 124 rises | 1.220 | .432 | .977 | 1.048 | 1.106 |
| Twelve new trajectories, 168 rises | .978 | .453 | .718 | .781 | .806 |

The first scorer counted another 72 scheduled events after capture when no target remained. The saved comparison excludes those ticks. Each learned reader reduced quiet RMS and kept all actual flashes within 15 degrees. All five arms passed 12/12 food, 12/12 reject and 12/12 sated, safe 36/36 each. Mean captures ranged from 1.55246 to 1.55283 seconds. Keep the old controller.

On old scene 4 at 2782 ms, straight error reached 7.72 degrees. Geometry got .23, learned readers 6.32 to 7.23. Holding displacement at .04 columns per tick over 120 starting positions, mean estimates were .013 to .015 for a faint spot and .040 to .041 for a bright spot. Two medium spots travelling together yielded .060 to .062, opposite motion averaged near zero. The network confounds speed with brightness and the number of moving lights. [Higher-order prediction](2315-prediction-for-higher-order-pascal-tree-of-rings.md).
