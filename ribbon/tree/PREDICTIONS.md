# Tree volumes in curved and flat space: predictions (written 2026-12-07 ~12:10, before any full run)
Task: parity tree, train at depth 3 (8 bits), test depths 3-7 (8-128 bits). Chance for the root: 50%.
Arms (3 seeds each): hyp a0.7 (screen: no crowding to depth 7), hyp a1.2 (crowding from depth 5: 3, 25, 97 node pairs), flat a0.7 (crowding already at depth 3: 8, then 41, 170, 629, 2191).
- H1. hyp a0.7 learns depth 3 (all nodes right >= 95%) in >= 2 of 3 seeds, and those keep the root >= 90% right at depth 7.
- H2. flat a0.7 learns depth 3 in >= 2 of 3 (crowding is fixed at the trained size), and its root falls below 70% by depth 5 in >= 2 of 3.
- H3. hyp a1.2 holds at depth 4 like hyp a0.7, and falls where crowding appears (depth 5 and beyond) in >= 2 of 3 (low confidence).
- Risk noted before running: parity is hard to learn; if hyp a0.7 does not learn depth 3, nothing is learned about scaling.
