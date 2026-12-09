## 2026-12-09 14:20 — Seeing bug with the averaged bearing eye: results, about as good; arrow length, not direction, sets the food


Follows the design entry (13:45). Raw: `vision/results/seebug_arena_seeA*.json`; table `vision/results/seebug_compare_A.txt`
(`python vision/seebug_compare.py`; pairs each run with the same bug in the same world). 6 conditions x 3 bugs x 30 worlds x 2 lengths.

**Food eaten (mean of 90 runs; paired difference against the old eye with the same bearing and steer seed).**

| condition | 4 segments | vs old eye | 8 segments | vs old eye |
|---|---|---|---|---|
| seeA1 | 13.22 | -0.28 (32 better / 33 worse) | 10.37 | -0.63 (21 / 44) |
| seeA2 | 13.32 | +0.19 (30 / 37) | 10.20 | -0.04 (28 / 35) |
| seeA3 | 12.93 | +0.31 (48 / 27) | 10.61 | +0.61 (32 / 29) |
| seeA1, eye of 8 units | 13.64 | +0.20 (35 / 32) | 9.99 | -1.32 (23 / 46) |
| seeA1, eye of 24 units | 12.60 | -0.71 (31 / 49) | 8.19 | -1.06 (28 / 49) |
| seeA1, density 2 | 13.16 | -0.07 vs seeA1 (15 / 18) | 10.17 | -0.20 vs seeA1 (14 / 13) |
| old bug (two eyes + seek) | 14.18 | | 8.62 | |
| teacher (hand rules) | 13.80 | | 7.70 | |

All new-eye bugs at 8 segments beat the old two-eye bug (+1.4 to +2.0, better in 47-55 of 90 worlds), except the 24-unit eye (-0.4).

**Against predictions.**
- Q1 roughly held: at 4 segments the new eye is within -0.3 to +0.3 of the old one (predicted -0.3 to -1; it is no worse).
- Q2 held: at 8 segments within 1 food (-0.6 to +0.6), all above the old bug.
- Q3 failed: the 24-unit eye is worse with the new eye (-0.7 and -1.1), although both eyes point well at 24 units (new 2-4 deg, old about 2 deg). The 8-unit eye is also worse at 8 segments (-1.3).
- Q4 held: density 2 is within 0.2 food of density 1.

**Reading.**
1. The averaged eye plugs into the bug with nothing retrained and eats about as much at the trained size; at density 2 too.
2. **What sets the food is the arrow's length, not its direction.** Arrow length / blob strength, eye seed 1: new 0.53 / 0.82 / 0.32 at
   8 / 12 / 24 units, old 0.50 / 1.01 / 0.46. Where the new arrow is shorter, the steer part turns more softly and the bug eats less.
   The open problem from LOG 12-08 12:40 (arrow length not standard across sizes) is now the main one.
3. Fix to try (not run): normalise the arrow (divide by the eye's mean read-out size, or train the bearing school with a length target
   at several eye sizes), or retrain steer on the arrow lengths the eye gives.
