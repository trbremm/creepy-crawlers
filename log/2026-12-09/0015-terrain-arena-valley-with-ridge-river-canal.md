## 2026-12-09 00:15 — Terrain arena: valley with ridge, river, canal, bridges; shore sense from shelf parts (design and predictions)


Thread "Build a richer arena with terrain" (person, 12-08 23:09: "a more interesting arena, with bridges, ridges, canals etc").

**Design.** A new engine `docs/terrain/terrain.js` (runs in the page and under node), on the arena's shelf bugs (`docs/arena/parts.js`, genomes as `docs/arena/arena.js` plus one slot).
- **The valley** (60 m square, cliff walls): a cliff **ridge** from the west wall to the river with one **pass**; a meandering **river** (3.6 m, flowing south 0.25 m/s) and a **canal** from the east (3.2 m); **three bridges** (4 m wide): river north (y = 17), river south (y = -19), canal (x = 19); a gentle **hill** in the south-east with berries on top. Four quarters: north-west (behind the ridge, reached only by the pass), south-west, north-east, south-east.
- **Physics on top of the unchanged body** (`VMilli`): uphill slows (speed x max(0.15, 1 - grade/0.9)), downhill speeds up to 1.3x, steeper than 0.9 blocks the step (cliff). In water a bug moves at 0.35x, drifts with the current, and **drowns after 3 s** with its centre in water (out for the season).
- **Food:** 36 pellets; 60% grow in the **blooming quarter**, which moves every 750 ticks (15 s; season 3000 ticks = 60 s); 12% berries on the hilltop; the rest anywhere on land. Staying on one bank starves you for part of the season.
- **The new sense, from shelf parts only (no training):** a second eye ring with the same trained bearing part sees **danger** (water and cliff edges within 4 m) instead of food. Its arrow goes through a **half-turn seam** (away) and the **arrow adder** from the fruit fly (shelf `sum_avg_s1..3`, built as `docs/fly` does at density 1) adds it to the food arrow before the steer part: `steer(adder(food, seam(g x danger)))`. Joins scale arrows by 0.3 into the adder's trained range (it is good to |a| = 0.5: error .02-.04, bad at 1: .2-.26, measured in JS); the bearing arrow is 0.7-0.9 typically. Danger gain g = 1.5, picked on a tuning world (seed 5, one season: g 0.75/1.5/3 -> drowned 4/0/0 of 12, food 3.1/3.3/1.9; no shore: 5 drowned, 3.8 food).

**Trials (planned):** `node docs/terrain/trials.js W 3 ARM 1.5` for world seeds W = 1, 2, 3 (valley seeds 1001-1003), 3 seasons each, ARM = none, adder 1, 2, 3, exact. The same 24 eye-ring bugs (random shelf choices, drawn once with seed 7) in every arm.
**Evolution (planned):** `node docs/terrain/run_node.js S 40` for S = 1, 2, 3: the arena's genome plus a shore slot (none / adder 1-3, 25% start with one) and a danger gain that mutates.

**Predictions (written before running):**
1. Drowning: the shore ring cuts drownings by at least half against no shore, for every adder seed, on all 3 world seeds.
2. Food: shore bugs eat at least as much as without (≥ 95%); I expect a small gain (5-20%) because fewer die, but the danger arrow also pushes bugs away from food on the bank, so it may be a wash.
3. Bridges: bugs with the shore ring cross between quarters at least as often, with a larger share of crossings over bridges (bank-following to the bridge). This is the least sure: the eye may see the two bridge-ends as danger and refuse the bridge.
4. Trained adders do within 10% of the exact adder on food and drownings.
5. Evolution: the shore slot spreads from 25% to over 60% of the population by generation 40 in at least 2 of 3 runs, and the eye ring (needed for it) gains share over the two-eye seek sense.
