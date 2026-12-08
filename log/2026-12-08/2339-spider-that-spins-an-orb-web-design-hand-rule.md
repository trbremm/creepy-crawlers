## 2026-12-08 23:39 — Spider that spins an orb web: design, hand-rule probe, predictions for the KEEP school


Owner (22:29): "Another experiment I was cogitating is a spider that builds spider webs." Standing guidance since 22:31: mini skill schools
that compound (each small skill reusable, built on shelf skills). Code: `spider/web.py` (world, sensors, sequencer, hand rules),
`spider/keep_school.py` (the new school), plan `spider/PLAN.md`.

**Design (an orb web in three behaviours, top view, kinematic body: speed 0.06 m/tick, turn 0.10 rad/tick at |s| = 1, slows when turning).**
- **Radii.** At the hub a hand rule picks the middle of the widest gap between the radii laid so far (ties: the one most ahead; the first
  radius goes where the spider faces) and puts a light there, 30 m out. The **shelf eye + steer** (`library/vision.py` Seer,
  bearing_s1 + steer_s1, N = 12, no retraining) steer to it. At the frame the spider glues the radius, turns round (reflex) and walks home
  with the same Seer seeing the hub as a light. Stops when the widest gap is under 36 deg.
- **Capture spiral.** From the frame, hub on the left, the spider keeps a spacing D0 = 0.45 m from the thread on its right (the frame on
  the first lap, the turn before after that). Two right feelers (side -90 deg, front-right -40 deg, 1.2 m long; touch = 1 - d / 1.2) feel the
  frame and the spiral, not the radii. **KEEP** = feels -> steer. Hand teacher: the line through the two touch points gives the thread's
  slant a and distance d; s = 1.5 a + 1.5 (D0 - d) / D0; nothing felt -> -0.5 (turn toward where the thread should be). Stops at 1.3 m
  from the hub.
- **Taut threads.** The thread is not the walked path: a radius is pulled straight from hub to frame; the spiral is glued where the walk
  crosses a radius and pulled straight between glue points. The feelers touch the taut threads.

**Hand-rule probe (no school yet), 10 frames (5-7 anchors at 4.5-6.5 m), 1 run each:** 10/10 webs finished; 16 radii each (the gap
pick halves gaps: 1, 2, 4, 8, 16), widest gap 24-27 deg; spiral 5.3-7.9 laps, spacing between glue points on a radius 0.47-0.49 m
(asked 0.45), CV 0.11-0.20; 0-1 self-crossings per web (4 of 10 have one). Each web has one near-zero spacing (min -0.05-0.03), not yet
located. Getting here: a first version where the shelf eye saw "emptiness" brightness directly (gap size per column) laid 29-63 radii
and bundled them: with two equal gaps either side of a radius the bearing arrow points between them, i.e. at the radius already there.
A per-trip commitment (one light) fixed it; the pick is now a hand rule.

**Schools (mini skills that compound):**
1. **KEEP** (new, this entry): [F(side, front), P, P] cell, averaged links, mixed density 0.5-3x, teacher one tick late, DAgger 3 rounds
   x 1,500 steps on spiral laps (round 0 by the teacher with steer noise, rounds 1-2 by the part). Seeds 1-3, cloud.
   Reuse beyond the web: wall following, keeping a lane next to a trail, the tentacle wrapping round a post at a distance.
2. Reused unchanged: the shelf eye (bearing ring, mirror-paired) + steer, for "walk to a light" (radii out, hub home).
3. Next school to replace a hand rule: **GAP**, a ring part on the hub's touch ring that lights only the middle of the widest gap (the
   pick); then the hub becomes an eye that sees gaps, and the Seer does the rest.

**Predictions (KEEP, written before the runs):**
- loss: the cell matches the teacher one tick late with RMSE <= 0.10 in 3/3 (the job is smooth, like seek's).
- closed loop at density 1: webs on 10 fresh frames with the cell as keeper finish in >= 9/10 per seed, spacing within 10% of the hand
  rule, at most 1 crossing per web, in 2 of 3 seeds at least. The one-tick lag of the port may make the spiral wobble more than the
  hand rule.
- at 2x and 3x density (jitter 0.05): within 20% of density 1 in the same seeds; at 0.5x: worse, maybe failing (as the eye parts).
