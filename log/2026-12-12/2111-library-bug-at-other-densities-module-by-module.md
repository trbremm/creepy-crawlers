## 2026-12-12 21:11 — Library bug at other densities, module by module: design and predictions


Thread "Direct the pending density fixes" (Director, takes over the open list of PR 177's thread, which is resolved).

**Why this first.** PR 177 gave every shelf part a ½x/1x/2x/3x verdict alone, and five new field parts hold ½x alone (angle, number to angle, wave invert, hold, override), but none is in a creature. Counting which creatures load each pending part (grep over creature code and toy exports): wave invert (critters bug, fish, octopus, crab, hopper, arena: 6), angle (critters twist, crab, hopper, arena, tentacle fish: 5), leg_s3 (critters, crab, hopper, arena: 4), seek_v3 (critters, hopper, arena: 3), hold/override (antennae scan, choice, biped brain, latch: 4), number to angle (fly, choice: 2). The critters library bug loads four of the top five, so it is the first board.

**What.** New `library/bug_density.py`: the critters toy's bugs A, C (4 segments) and B (8 segments) from `library/export_libbug.py`, every strip of the chosen modules a fresh `fieldpart.CloudStrip` at density M (old parts thinned or copied, field parts resampled, even field rings, averaged links, jitter 0.05), the other modules exact 1x. Fresh food worlds 300000+ (the toy bugs were picked on 100000+). `SWAP` replaces a module's parts by their field version of the same seed (wave/clock, twist angle, seek, cord relay → frelay). Legs have no field version.

**Arms**, each bug × M ∈ {½, 2, 3} × 10 worlds: all modules at M; each module alone at M; all at M with each swap and with every swap. Controls: exact 1x; all modules as a 1x jittered cloud.

**Predictions** (written before the grid; smoke run: bug A 1x 16.5 food, ½x all 0.0, ½x with all four swaps 0.5 on 2 worlds).
1. At ½x the legs alone kill the bug (leg_s3 is 0.01–0.05 walk ratio at ½x alone); seek alone costs about half the food; the wave and the twist cost little because the clock ring re-drives the wave.
2. At 2x–3x legs alone still cost most (leg_s3 2x .07–.55), so the bug is 1x-only until legs get a field school.
3. Swaps help only in the module they replace: field wave/twist recover their own single-module loss at ½x, but the whole bug stays near 0 at ½x because of legs.
What would change my mind: if legs at ½x alone keep the bug eating, the leg cell's walk-ratio test is too strict and leg is not the blocker.
