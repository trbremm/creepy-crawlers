## 2026-12-08 23:18 — Antennae that pivot and scan: design and predictions (before running)


**Owner (23:11):** "And what can we do with all the lessons learned to improve the antenas?" ... "They should be able to pivot and scan".

**The failure it answers** (LOG 15:11): in the toy, head-on into a wide pile of fallen wood both fixed feelers touch (0.57 / 0.45), the
antenna part (v3, never met its bar) gives a steer of 0.1-0.2 and the bug stays jammed. Python's log arena (thin rows of posts) never showed it.

**Design** (`library/antscan.py`):
- **Wood-pile arena in Python.** The 20 m food disc of `bug/bug.py` (10 food, 60 s, 4 segments) with wood laid as the toy's `scatterWood`:
  2 fallen trees (8-12 m, posts tapering 0.6-0.8 -> 0.4 m, 4-6 side branches 2.5-5 m) and 5 branches (4-8 m, 1-2 stubs), nothing within 3 m of
  the start. The bug is the library stage C bug (`library/arena.py` pools: library clock, wave, relay cord and seek, old legs), 8 seed mixes x
  6 worlds, the same mixes and worlds for every arm (paired). Stuck = share of 5 s windows in which the head moves < 0.3 m.
- **Pivot and scan.** Each feeler pivots at its base. Its angle is swept by the bug's **own walking clock** (the shelf clock ring, period 16
  ticks = 0.32 s), so no new part: phi = +-0.5 + 0.4 c (in phase: both swing left, then right) or +-(0.5 + 0.4 c) (mirror: open and close).
  Only the 7-slice ring holds its beat for a whole day (n = 11, 15, 23 die or drift by tick 3,000 in seed 3; checked tonight), so the sweep
  is fast (about 3 Hz), like a cockroach's antennal flick.
- **Where along.** A feeler reports 1 - (distance to the first contact) / (feeler length): a fraction, so the same part should serve feelers of
  1.0, 1.5 and 2.0 m. (The drum skin's job, independence from cell spacing, does not arise for a one-number feeler; this is its analogue.)
- **Read against the angle.** Each feeler writes the arrow touch x (sin phi, cos phi) (lateral, forward; left > 0) into a field slice: the
  standard field port, so the part hears where round the head the touch is.
- **Mirror pair.** steer = (g(x) - g(mirror x)) / 2 for one cell g (layout [F steer, F own feeler, P, P, F other feeler], out = slice 2). As the
  bearing eye: no handedness by construction. A perfectly symmetric input would give 0; the in-phase sweep makes inputs asymmetric.
- **Escape (the teacher).** The old teacher, (1 - m) s + 2 (fr - fl) + 1.5 min(fl, fr), turns weakly head-on. The new one **commits**: at the
  first touch it picks the turn away from the side of the summed arrows and holds it while the held touch (x 0.96 per tick) stays above 0.04;
  steer (1 - hm) s + d min(1, 0.3 + 1.4 hm), so it turns hard when the touch is near the base.
- **School.** Inputs recorded from arena days with the hand teacher driving (6 mixes x 4 worlds per seed, 150-tick windows that hold a touch,
  plus 15% without), teacher computed on them, mirrored copies in half the batch; averaged links with a new density each batch (0.5-3x,
  jitter 0.05; `density.DenseStrip`, owner rule PR 42); 2,000 steps, 3 seeds. Bar: RMSE to the teacher <= 0.10 on held-out windows at 1x.

**Arms** (arena): none; v3 s1-s3 (the shelf antenna, fixed feelers: the current bug with antennae); hand_fixed_old (the old teacher
exactly, fixed feelers); hand_fixed (latch, fixed feelers); hand_scan (latch, scanning); the trained cells; scan mirror phase; feelers 1.0 / 2.0 m.

**Predictions.**
1. No antenna: stuck >= 0.20 in the wood world (one trial day: 0.36).
2. v3 cells: stuck lower than none but well above 0.05; food within 1 of none.
3. hand_fixed_old: better than the v3 cells (it is what they were trained to be) but jams remain (stuck >= 0.05).
4. The latch does most of the work: hand_fixed stuck < 0.05, food +2 or more over none.
5. Scanning adds little on top of the latch: hand_scan within 0.02 stuck and 0.5 food of hand_fixed. Mirror phase about the same as in phase.
6. School: 1-2 of 3 seeds meet the bar (the latch is a long memory); those within 1 food of hand_scan; RMSE at 2x and 3x within 1.5x of 1x; 0.5x weak.
7. Feelers 1.0 and 2.0 m: hand_scan keeps stuck < 0.05 at both.

Runs in the cloud container (4 CPU), not on FP-WORKSTN-007 or Roland (it is night in Amsterdam; each arm is about 4 min).
