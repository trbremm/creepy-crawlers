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
