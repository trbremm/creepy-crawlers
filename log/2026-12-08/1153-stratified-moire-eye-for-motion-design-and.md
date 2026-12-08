## 2026-12-08 11:53 — Stratified moire eye for motion: design and predictions


**Ask (owner, 11:46, in the vision thread):** "Stratified volume for movement? Using moire as a principle."

**Design (`vision/strat.py`).** Two strata of slices round the same ring, linked only by distance (no wires):
- stratum 0: N slices at pitch 1 (the ommatidia); stratum 1: N + 1 slices at pitch N / (N + 1), radius offset 0.7 (within reach 1.6).
- The pitches differ by one slice per turn, so the distances between the strata's points drift once round the ring: the links carry one
  moire beat per turn (a vernier). A slide of the scene by a fraction of a spacing moves where the strata line up by N times as much.
- Each stratum has its own part (16 points, learned places and curves). Stratum 1 sees the scene at its own bearings, one tick late
  (`DELAY=1`, the delayed arm of a classic motion detector). Brightness only (`DERIV=0`): no hand-made high-pass input.
- Read-out as motion.py: mean of stratum 0's read-outs, teacher v / 0.5. Same scenes, 3,000 steps, N = 12, seeds 1-3.
- **Control:** the same two strata at equal pitch (`MOIRE=0`, N + 0 slices, no beat), 3 seeds.
- Compared with motion v1 (one stratum, brightness only: did not learn, 1 seed) and motion v2 (one stratum + high-pass input: works,
  3 seeds; numbers in the results entry). New score `sign_slow`: sign agreement for slow motion, 0.02 < |v/0.5| < 0.2 (motion.py now
  reports it too).

**Predictions.**
- S1: the moire eye learns motion from brightness alone (sign >= 0.9 at N = 12) in at least 2 of 3 seeds, where one stratum (v1) did not.
- S2: the equal-pitch control also learns (the delay, not the moire, is what makes a motion detector), but less well on slow motion:
  `sign_slow` higher for moire than control by at least 0.05. This is the moire claim proper; I am not confident in it (50/50).
- S3: moire at other N (stratum 1 always N + 1): holds within 0.1 of N = 12 in sign agreement at 8-32.
