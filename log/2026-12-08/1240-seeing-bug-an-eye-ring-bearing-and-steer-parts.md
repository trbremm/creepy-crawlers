## 2026-12-08 12:40 — Seeing bug: an eye ring, bearing and steer parts replace the two hand-computed eyes; worse at 4 segments, better at 8


**Run.** `SUF=_dark CONDS=<cond> OUT=_<cond> python vision/seebug.py` for cond in old, see1, see2, see3, see1_N8, see1_N24, teacher;
4 and 8 segments; bugs 2222, 3333, 3111 (wave, cord, leg, seek seeds; `_dark` seek, as in the toy); 30 worlds each (world seeds
100000+, the same worlds for every condition); 60 s. Code: `vision/seebug.py` (new). Raw: `vision/results/seebug_arena_*.json`,
summary `vision/results/seebug_summary.txt`.
- `see<b>`: the bug's two hand-computed food eyes and seek part are replaced by a ring of 12 food eyes (brightness = (1 - d/15) times a
  Gaussian acceptance of half a spacing, max over food; it sees all round) -> bearing v3 (mirror-paired, seed b) -> arrow -> steer part
  (seed b). Wave, cord and legs unchanged. `see1_N8`, `see1_N24`: the same parts on eyes of 8 and 24 units (never trained).
- **I wrote no numeric prediction for this arena before running it**, only "compare with the old seek bugs and the teacher" (PLAN). So
  the numbers below are not a test of a prediction.

**Food eaten (mean over 3 bugs x 30 worlds; paired difference against the old bug in the same world).**

| condition | 4 segments | vs old (better / worse of 90) | 8 segments | vs old (better / worse of 90) |
|---|---|---|---|---|
| old (two eyes + seek part) | 14.18 | | 8.62 | |
| see1 | 13.50 | -0.68 (38 / 43) | **11.00** | **+2.38 (57 / 28)** |
| see2 | 13.13 | -1.04 (33 / 49) | 10.24 | +1.62 (50 / 32) |
| see3 | 12.62 | -1.56 (30 / 53) | 10.00 | +1.38 (51 / 36) |
| see1, eye of 8 units | 13.44 | -0.73 (36 / 42) | **11.31** | +2.69 (63 / 25) |
| see1, eye of 24 units | 13.31 | -0.87 (32 / 49) | 9.24 | +0.62 (44 / 37) |
| teacher (all hand rules) | 13.80 | | 7.70 | |

**Reading.**
1. The bearing part plugs into the bug with nothing retrained, on all 3 seeds, and on eyes of 8 and 24 units too: every bug walks and eats.
2. **At 4 segments it is a little worse** than the old seek part (-0.7 to -1.6 food, worse in more worlds than better). **At 8 segments
   it is clearly better** (+1.4 to +2.4, better in 50-57 of 90 worlds against 28-36 worse), and above the hand-rule teacher (7.7).
   My guess, not tested: the long bug turns slowly, so seeing food behind it and turning early (the ring sees all round; the old eyes
   only the front 90 deg each side) pays; the short bug turns fast, and the steer part's softer turn (its RMSE is 0.37) costs it.
3. The 24-unit eye is the weakest of the see bugs at 8 segments; its arrow is shorter (about 0.4 of standard), so the steer part's gain
   is lower. Consistent with the bearing school's open problem: the arrow length is not standard across sizes.

**Next.** Steer part trained on the arrow lengths the eye actually gives; edges and looming schools; moire as a read-out or in time.
Site: `docs/vision/` (new page, recorded runs from `vision/export_site.py`), journal line, landing-page button.
