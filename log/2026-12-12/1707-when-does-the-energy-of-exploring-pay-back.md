## 2026-12-12 17:07 — When does the energy of exploring pay back

Base 088f1141. The repeated rightward target in Chrome saved time but spent more drive joules. Count supply joules including 0.38 W idle from visit one. Replay 24 visits to each of 12 bearings on each of three bodies. Each action gets its own closed-loop trip under the same seed. Only chosen feedback enters memory. Compare school, current feelings, energy with declining probes, and adding a penalty for changes of power. Recheck on visits 5 and 13, then increasingly rarely. Expect accumulated supply savings to grow after exploration. Watch for misses and extra joules even if smoothness improves.

Try the frozen eye lamina as a differentiator of power. Uniform ring flicker represents total watts, so a change of brightness means a change in watts per tick. Test all three density-trained seeds against signed finite differences and a constant-power control. Expect positive correlation above .7. Squaring the response before summing avoids cancellation at rest. The derivative alone cannot distinguish steady cheap and expensive motion.

After the stationary comparison, test replacing routine rechecks with surprise. Rotate balanced to weak left, weak left to weak right, weak right to balanced after 12 visits. Compare settled, scheduled and surprise rechecks. Predict the seed 3 eye, selected after seeing the correlations, can flag a change before a repeated costly habit. Trigger one probe next visit if squared eye response sum shifts by >30% from its moving mean, compared with a 10% supply shift. Score stationary and rotated separately. This reuses the trips and is exploratory.

## An eye for effort

Run python -B sphero/effort-eye.py. Node generates 1,728 closed-loop simulated trips (two choices, 12 headings at .23 m, three bodies, visits 1-24 using seeds 311-334). All arrived without impact. Python replays the choices with separate memories, reading one outcome per decision. Motion resets each trip. Only choice memory persists. Training, computation and reset energy are excluded. This isolates repeated approaches on clear ground.

The [frozen lamina](../../vision/gap.py) got a six-column uniform field at density 1, brightness .2 + drive watts / 8 after 20 quiet ticks. Mean ring response versus clipped change in watts divided by two correlated .846, .921 and .756 on seeds 2-4. At 20 ms per tick this reference is power slope divided by 100 W/s. Steady .2 W and 1 W produced mean absolute responses under .032. A small steady bias can still accumulate. The sum of squared responses measures fluctuations and depends on duration. It cannot replace energy.

| Policy across 864 choices | Supply J | Drive J | Sum of squared reference changes |
| --- | ---: | ---: | ---: |
| School | 1895.71 | 838.73 | 122.36 |
| Current live rule | 1884.87 | 854.88 | 97.86 |
| Supply with probes on 5 and 13 | 1880.20 | 847.13 | 100.74 |
| Add .25 times squared ring changes, each seed | 1880.25 | 847.00 | 101.05 |
| Add 2 times squared seed 3 changes | 1887.55 | 856.32 | 93.56 |
| Supply without forced probes after visit 2 | 1841.62 | 816.51 | 105.34 |

The last comparison was added after the initial runs. Keep updating the used end. Cumulative savings versus school crossed zero on visit 7 after a 13.1 J exploration deficit at visit 2. At 24 visits balanced saved 41.59 J, weak left saved 18.99 J, weak right lost 6.49 J. The live rule first crossed at 7 too, then spent its gains exploring again on visits 9 and 17.

Rotate memory owners after visit 12 without warning. The same three bodies now inherit a different history. Use the same surprise threshold for each eye and numerical reference. A surprise asks to try the other end next time. These thresholds have different sensitivities across signals.

| Recheck rule | Extra trials stable / changed | Supply J after rotation, all 24 visits |
| --- | --- | --- |
| None | 0 / 0 | 1871.37 |
| Eye 2 | 1 / 25 | 1869.91 |
| Eye 3 | 0 / 22 | 1869.93 |
| Eye 4 | 0 / 10 | 1872.89 |
| Numerical slope | 2 / 88 | 1882.45 |
| Supply jump | 2 / 14 | 1873.60 |

The eye detects change. Its case for saving energy is weak and mixed across seeds. Retain the toy as-is. Next separate recognition of unfamiliar effort from the decision to probe, compare equal probe counts, and try a real change in floor rather than permuting memories.
