## 2026-12-09 14:40 — Decision volume step 6 results: counted drives (two-way chain integrator)


Design and predictions: LOG 2026-12-09 13:54. Code: library/twoway.py (school + Tape), decide/integrator.py (Counter, Drives, bench),
decide/drive_check.py (counted vs body on live meadows), decide/drive_summary.py; decide/meadow.py gets an `ate` sense (foods eaten last
tick); decide/choose.py `DRIVES=chain` (IPART, ILEVEL); toy docs/decide/ (brain.js Tape/Counter/Drives, "Drives" switch).

**Fix before the school:** the tape writes its field slices BEFORE the step, so the first slice hears this tick's value (else every
tick is one extra tick late and the target is impossible: loss stuck at .125 in a first launch, killed).

**Two-way relay school** (SEED 1-3, 3000 steps, CURR 800, lr .003, warm start relay_avg_s3; ~6.5 min each, cloud container):
counter level RMSE (16 slices, longer than the 12 trained; clamped random walk, 32 x 200 ticks; full range 1):

| part | ½x | 1x | 2x | 3x | 24 slices 1x-3x |
|---|---|---|---|---|---|
| relay_avg_s3 + its mirror (shape only) | .169 | .135 | .129 | .150 | |
| twoway_s1 | .143 / .066 | .029 | .025 / .031 | .028 / .037 | .025-.031 |
| twoway_s2 | .097 / .087 | .027 | .029 / .029 | .029 / .033 | .019-.027 |
| twoway_s3 | .137 / .051 | .040 | .042 / .035 | .032 / .038 | .018-.033 |

Bar (< .05 at ½x-3x): met at 1x-3x by 3/3, missed at ½x by 3/3 (so `ready: false` in the json; the board uses it at 1x-3x).
As predicted, the random two-way tape stays imprecise (RMSE .20-.28 at 1x-3x): a good counter, not yet a tape.
Profile: a clean thermometer, but the front edge is a 2-slice ramp, so the level runs about one tick (1/16) behind while rising.

**Counted vs body on live meadows** (drive_check, hand board, 32 worlds 7000+, twoway_s1):
v1 (spikes at a whole tick pending, fixed ±0.8 scale): hunger RMSE .07-.11 (bias -.03 to -.10), fatigue .07-.09 (bias -.04 to -.07).
Two fixes, no training: spikes fire at HALF a tick pending (rounding, not flooring; flooring kept the count half a tick behind), and a
power-on calibration probe reads the empty and the full chain and rescales between them (ILEVEL=probe; s1/s3 overshoot to -0.93 when
empty). v2: hunger .044-.054, fatigue .048-.065 (bias about -.06 left: the edge lag). Count read-out (slices with x > 0): no better.

**Board, 256 fresh worlds 9000-9255, scaffold (body numbers) vs counted (v2, twoway_s1), same worlds and senses:**
decide/results/drive_summary.md. Mean difference counted - body:
- hand rule, 1x-3x: -0.13 pts (9 boards, -1.09 to +0.88); ½x: -0.37 (3 boards)
- trained gates (es_v2 s1-4), 1x-3x: -0.11 pts (12 boards, -1.07 to +0.92); ½x: -0.25 (4 boards)
- per-board SEM is about .38, the old board-noise yardstick ±1.7: no board differs by more than noise.
- v1 (before the two fixes): hand +0.12, gates -0.12, ½x -0.44 / -0.53: the board did not feel the better drives (results/drv_v1_floor_mean/).
- other part seeds (board seed 2, hand / gates, 1x 2x 3x): twoway_s2 8.51 8.45 8.18 / 8.44 7.23 8.43; twoway_s3 8.79 8.11 7.99 / 8.01 6.70 8.02;
  body numbers 8.66 8.39 7.83 / 7.88 7.34 8.10. 3/3 part seeds hold.
Predictions: "2/3 seeds pass at 1x-3x" -> 3/3 ✓; "½x worse" ✓; "tape > .15" ✓; "board within noise of the scaffolds" ✓.

**What this means.** The bug no longer reads its own energy and fatigue: it counts them, from a clock, an 'ate' sense and its speed sense,
in a chain part that shifts both ways, and chooses as well as with the true numbers at 1x-3x. Still hand-written: the spike makers (rates
copied from the meadow's body, as a sense tuned to its body) and the latch thresholds. The toy runs the counted drives by default
(JS = Python to 1.6e-4 over 6 x 300 ticks, `node decide/toy_test.js`).

**Next:** ½x (the part is a chain: try the field-part recipe of PR 81 on it); a second use of the two-way chain: the reverse ruler
(it can count back down instead of forgetting), the antenna commit's "how long have I held", the Turing machine's tape (needs the
random-value precision first); then step 7 (rest-gate DAgger, latch comparators as a cell).
