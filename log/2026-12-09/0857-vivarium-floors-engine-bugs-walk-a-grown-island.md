## 2026-12-09 08:57 — Vivarium floors engine: bugs walk a grown island of floors, stairs and bridges


Follows LOG 2026-12-09 08:16 (the floating island) and the generator commit (docs/vivarium/world.js). Owner: "levels, overlaps",
"practical but not realistic, dreamy", "just use what makes sense".

**What was built**
- `docs/vivarium/floors.js`: walking engine over `VivWorld.grow(seed)`. Regions = floors + raised terraces (flat, own outline and
  height); ponds are holes; a terrace is a wall seen from its floor. Links (world stairs/ramps/bridges + each terrace's ramp) are
  strips: a step onto the first 2 m of a strip, moving into it, puts the bug on the link; height follows the strip; it leaves only at
  the ends. Walking off an outline with a region below = dreamy drift down (2 m/s, 25% steering); over the void = wall (slide along
  it, v2). Senses: food only on own region (both ends on a link); danger ring = outline points of own region (link heads left out).
- `docs/vivarium/vivland.js`: the terrain arena's bugs (shelf parts, eye ring, optional shore sense) on the floors. 40 food; 60% blooms
  on one region that changes every 750 ticks (15 s), rest by area. Season 3000 ticks.
- `docs/vivarium/run_node.js ISLAND SEASONS ARM [drop= wgain= window=]`: 24 fixed seeing bugs (terrain trials genomes, seed 7).
- "window" (v3): a link's foot shows the bug food within 10 m of the link's far end (a geometric lure, no training).

**Predictions** (written before v1): links get used rarely without a reason to cross; drift-down raises floor visits; the shore sense
(tuned for rivers, gain 1.5) will be too strong on small floors.

**Results** (4 islands x 2 seasons = 8 seasons x 24 bugs per row; food per bug per season; links/falls/blocked summed over 24 bugs per season)

| arm | food | links | falls | blocked ticks | regions visited/bug |
|---|---|---|---|---|---|
| v1 plain, drop, no slide | 5.51 | 11.1 | 7.8 | 17.6k | 1.48 |
| v1 plain, no drop | 4.95 | 15.4 | 0 | 21.8k | 1.24 |
| v1 shore 1.5, drop | 3.54 | 10.3 | 1.9 | 4.8k | 1.29 |
| v2 plain, drop, slide | 6.22 | 11.9 | 6.6 | 9.9k | 1.45 |
| v2 plain, no drop, slide | 5.62 | 15.8 | 0 | 12.4k | 1.25 |
| v2 shore 0.5 | 5.87 | 12.5 | 3.8 | 4.3k | 1.40 |
| v2 shore 1.5 | 4.10 | 11.0 | 2.0 | 3.4k | 1.31 |
| **v3 plain + window 10** | **6.93** | **41.5** | 6.3 | 3.6k | **1.84** |
| v3 shore 0.5 + window 10 | 6.02 | 38.0 | 3.9 | 2.4k | 1.72 |

Per season, v3 window vs v2 plain (same islands, same bugs): 8.75/7.29, 8.38/7.75, 5.00/3.92, 6.54/5.08, 8.04/7.04, 6.88/8.13,
6.29/5.46, 5.58/5.08: better in 7 of 8.
Raw: docs/vivarium/results/floors_*.json, floors_runs_v1..v3.log.

**Reading.** Predictions held. Without a lure bugs stay on the floor they start on (1.2-1.5 regions each); drifting down helps a
little (+11% food). Sliding along walls instead of stopping halves the stuck ticks and adds 13% food. The window (food seen at
the stair foot) triples link use and gives +11% food over v2 in 7/8 seasons: a purely geometric join (the far end's food mapped to
the near foot), no training. The shore sense hurts on small floors: every edge is danger (gain 1.5: -34% food; 0.5: -6%), though
it cuts stuck ticks. Failure logged: shore as tuned for the river is wrong here.

**Page.** docs/vivarium/index.html is now live: the island baked once per view (one layer per chunk/link so upper floors cover bugs
below), 24 bugs drawn as the doodle-style bead bodies with knee legs, food (red = bloom floor, mushrooms under overhangs), drag to
turn, wheel zoom, n/p next island, space pause. 28-38 fps headless at 1400x900.

**Next.** Move the critters toy onto floors (its island becomes a generated island); terrain arena and aquarium next; a "stair
memory" or relay so a bug can follow a lure it can no longer see.
