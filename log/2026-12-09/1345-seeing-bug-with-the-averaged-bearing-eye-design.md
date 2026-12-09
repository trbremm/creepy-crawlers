## 2026-12-09 13:45 — Seeing bug with the averaged bearing eye: design and predictions


Owner picked option 1 ("1", 12-09 13:43): swap the bearing eye trained under the averaging rule into the seeing bug.

**Code.** `vision/stack.py`: `init()` / `step()` (one tick at a time; equals `run()` exactly, checked). `vision/seebug.py`: `SeerA`, the
mirror-paired density-averaged eye (`chi_mirpair_s<b>`, LOG 12-08 18:56) -> arrow -> the same steer part `steer_s<b>`; conditions
`seeA<b>[_N<n>][_m<d>]`. Nothing retrained.

**Run.** `SUF=_dark CONDS=<cond> OUT=_<cond> python vision/seebug.py` for seeA1, seeA2, seeA3, seeA1_N8, seeA1_N24, seeA1_m2;
4 and 8 segments; bugs 2222, 3333, 3111; the same 30 worlds as LOG 12-08 12:40 (rerun of see1 world 0 gives the same food, so the
old conditions are compared from their files).

**Predictions.**
- Q1: the new eye's arrow is about 0.8 of the old eye's length at N = 12 (0.79-0.82 vs 0.99-1.01), so the steer part turns more softly.
  At 4 segments (where the soft turn already cost food) seeA is a little worse than see: -0.3 to -1 food against the same seed.
- Q2: at 8 segments seeA is about as good as see (within 1 food), still above the old bug (8.6).
- Q3: the eye of 24 units does better with the new eye than with the old (the new eye is right at 24 units: 2-4 deg), by +0.5 or more
  at 8 segments; the eye of 8 units the same as before.
- Q4: at density 2 (seeA1_m2) the bug eats within 0.5 food of density 1.
