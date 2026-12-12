## 2026-12-12 21:20 — The biped's Stand controller as a wiring file


The toys thread listed what the biped's boards need beyond the fly's glue (biped/brain.py Stand and LocalLegs). Stand, the first and easiest, is done here. It has three adders and no stance swap.

**Code.** New geometry ops in `volumes/mixed_board.py` + `mixed_native.py`: `pack` (two dips into one arrow, two laws per adder input), `shift` / `shift_dip` (+ constant, so k·(c − s) = scale(shift(s, −c), −k)), `clip` (per component), `scale_xy` (a different gain per component). `volumes/boards/strip_stand.json`: Stand's glue in the wiring around three field adders (fsum_L1H3_s1, 1×). STAND and IN are module parameters (exact rationals). The ankle midpoint, the spread reference and the joint map stay body glue.

**Check.** The board also outputs the six clipped adder inputs. `test_strip.StandBoard` re-derives them from Stand's formulas, written out again in the test. On the four probe drives (128 ticks), the board's adder inputs equal Stand's formulas to < 1e-12, including the delayed cross-feed a2 = 0.5·o0.y/IN. Native C++ matches Python to 4.4e-16.

**What this is not.** It doesn't show the biped stands with the compiled board: the toy replays MuJoCo runs, so that needs a re-recording through the Python runner with MuJoCo (later, outside CI). The board also uses the field adder at rng-0 placement, while biped/board.py samples its own. LocalLegs (walk) still needs the stance/swing swap. Following the toys thread's suggestion, that stays a body-side mux for now; a gate cell would be the volume answer.

**Door follow-up (IR thread, 21:20).** `boards/strip_mixed.json` used wave_invert_s2, one of the summed parts that were kept on purpose, so it fails the shelf door. It now uses the averaged field inverter wave_invert_field_s1. Its a − b got worse on the probe drives: RMSE 0.062 smooth / 0.119 steps, against 0.036 / 0.090 with the summed inverter (quiet 0.002, pulse 0.022). This matches the 12-08 finding that the averaged inverter is less precise; the door's rule wins here. The legacy boards fly.json, fly-frozen.json and mixed.json (toy-export adder) retire once the toys switch to strip_fly; the toys thread is doing that.
