# Tree volumes in curved and flat space: predictions (written 2026-12-07 ~12:10, before any full run)
Task: parity tree, train at depth 3 (8 bits), test depths 3-7 (8-128 bits). Chance for the root: 50%.
Arms (3 seeds each): hyp a0.7 (screen: no crowding to depth 7), hyp a1.2 (crowding from depth 5: 3, 25, 97 node pairs), flat a0.7 (crowding already at depth 3: 8, then 41, 170, 629, 2191).
- H1. hyp a0.7 learns depth 3 (all nodes right >= 95%) in >= 2 of 3 seeds, and those keep the root >= 90% right at depth 7.
- H2. flat a0.7 learns depth 3 in >= 2 of 3 (crowding is fixed at the trained size), and its root falls below 70% by depth 5 in >= 2 of 3.
- H3. hyp a1.2 holds at depth 4 like hyp a0.7, and falls where crowding appears (depth 5 and beyond) in >= 2 of 3 (low confidence).
- Risk noted before running: parity is hard to learn; if hyp a0.7 does not learn depth 3, nothing is learned about scaling.

# AND/OR tree (written 2026-12-07 14:35, before running)
Every internal node is told its gate (AND or OR, chosen at random per node and per tree; part of the circuit, like a component on a board); it must answer the gate applied to its two children's answers. A flood of activity cannot do it (reported: "flood" = answering 'something below is on'). Train depth 3, test 3-7. Arms: curved 0.7, flat 0.7, curved 1.2 (crowding from depth 5); 3 seeds each.
- A1. Curved 0.7 learns depth 3 (every node right >= 95%) in >= 2 of 3, and keeps every node right >= 90% at depth 7 in those.
- A2. Flat 0.7 learns depth 3 in >= 2 of 3, and is below 50% every-node-right by depth 5 in >= 2 of 3.
- A3. Curved 1.2: like curved 0.7 at depth 4, worse than it at depth 6-7 in >= 2 of 3.
- Risk: as with parity, the deeper levels may not be learned at all; then nothing about scaling.

# AND/OR, follow-up (14:55, after the first runs, before these): train at depth 4 instead of 3 (curved 0.7, 3 seeds)
The curved volume's errors at depth 7 sit at the top levels and do not go away with 4x longer settling: a small per-level error compounds. Guess: training on longer chains (depth 4) reduces it; every node right at depth 7 >= 0.7 in >= 2 of 3 (it was 0.04, 0.64, 0.34).
Result: every node right at depth 7 = 0.03 / 0.94 / 0.73 (was 0.04 / 0.64 / 0.34). Held in 2 of 3. Seed 1 stays stuck: depth of training is not its problem.

# Sphere (17:30, written before any run). spherevol.py: light one spot, only the opposite spot must end up on. Train radii 2 and 2.5, test 2, 3, 4, 6.
S1. The sphere learns it at the trained radii: ok >= 0.8 at R2 in >= 2 of 3 seeds.
S2. The flat disc (task: the spot mirrored through the centre) does not: ok < 0.2 at every radius, 3 of 3.
S3. Growing the sphere hurts, because it gets flatter (a sphere has one size per curvature, unlike the tree): ok at R6 at most half of ok at R2.
    If S3 fails (it holds up at R6), then the rule found is "where fronts close in from all sides", which does not care about curvature.
(17:55, before the real runs) Setup change: training the held answer from scratch stalled (loss 0.693 in 2 tries). Added a learned gate and a first phase that trains only the
"flash" (strongest each point has been). Predictions S1-S3 now apply to both the flash and the held answer; I expect the flash to be the easier one.
(18:35) Screen with no training (sphere_screen.py, hand-built wave, 40 sources per shape): with a smooth input spot, the opposite point is the brightest place
in 40/40 sources at every radius 2-8 on the sphere, and the focusing gets stronger as the sphere grows (target / median peak 2.4 -> 8.2). Flat disc: 20-42%.
(A one-point kick failed everywhere: short waves stay near the source.) The trained volume now gets the same smooth spot as input (BUMP=1). Predictions S1-S3 unchanged.
Result (19:30), 3 seeds each:
S1 HELD: sphere held answer at radius 2 = 0.98 / 1.00 / 1.00 at S steps (0.97 / 0.90 / 0.95 at S+12).
S2 HELD with one blemish: flat disc ok <= 0.12 everywhere except seed 1 at radius 2, S+12 steps: 0.27.
S3 HELD, more strongly than guessed: radius 3 fails (0 / 0 / 0 at S; seed 2 recovers to 0.93-1.00 with 2-4x the steps), radius 4 and 6 fail in all 3 (seed 1 at radius 4 points at the
   right spot, hit 0.97, but other spots are on too). The hand-built wave gets better with size, the trained volume does not: it learned its trained sphere, not the wave.

# Sphere, meeting point (19:45, before running). TASK=meet: two smooth spots at once (at least 2 apart); only the points equally far from both
# (|d_a - d_b| < 0.35: a circle on the sphere, a line on the disc) must end up on. Scored per example: recall and precision of the on points, ok = both >= 0.8.
# Train radii 2 and 2.5, test 2, 2.5 (and 3 for information). 3 seeds per shape. Same volume and recipe as TASK=anti.
M1. Sphere learns it: ok >= 0.8 at radius 2 in >= 2 of 3 (held answer, S steps).
M2. The flat disc learns it too (two colliding waves meet halfway in flat space as well), but worse: >= 0.2 below the sphere at radius 2 in >= 2 of 3,
    because waves bouncing off the disc's edge meet in false places.
M3. Radius 2.5 (also trained) within 0.1 of radius 2 for the sphere.
Result (20:55), 3 seeds each, radius 2, held answer at S steps:
M1 FAILED as written: ok (recall and precision >= 0.8) = 0.00 / 0.00 / 0.00. The sphere finds the whole halfway circle (recall .95-.99) but draws it about twice as thick (precision .50-.61).
   With 2x tolerance on precision (chosen AFTER seeing the results, as the opposite-point task's 'clean' used 2x): sphere 1.00 / 0.08 / 0.98.
M2: strict ok is 0 for both shapes, so not decidable as written. On the 2x-tolerance score: sphere above flat by >= 0.2 in 2 of 3 (1.00 vs .52, .98 vs 0; seed 2 .08 vs 0).
   Flat precision is lower in 3 of 3 (.16-.44 vs .50-.61); flat seed 3 misses most of the line (recall .34).
M3 (2x tolerance): radius 2.5 within 0.1 of radius 2 in 2 of 3 (1.00/.90, .08/.00; seed 3 .98/.33).
