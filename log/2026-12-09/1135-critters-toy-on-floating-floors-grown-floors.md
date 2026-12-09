## 2026-12-09 11:35 — Critters toy on floating floors: grown floors round and over the island, bugs climb and cross


Owner 11:15 "do it" (move the main critters toy onto the vivarium islands), after PR 68 merged. Follows LOG 2026-12-09 0857.

**Design.** The critters island stays the ground floor, with all its own rules (height field, wood, ponds, pits, tunnels, warmth).
`VivWorld.grow(seed, { base: { rad, R: 62, depth: 120, gap: 14 }, scale: 2.2 })` grows 5-9 floors round it (beside, above at
z 13-21 m over the island, below at -3 to -12 m), joined by rope bridges, floating stairs and ramps. `floors.js` got hooks for
an uneven ground floor (`walk0`, `z0`, `enter`); the toy's `groundMove` uses the island's own rules on the island and the floors
engine off it. While a bug steps or is drawn, `FLCUR` / `FLZ` hold its floor and height: `HT` returns the floor's height,
`nearStones` gives only that floor's edge as posts (0.7 m past the edge, so a bug can still step off and drift down),
`dangerPts` that floor's rim, `tempAt` 0.64 (0.42 under an overhang); berries, pits, tunnels and the spider are island-only.
Moths: a floor is kept at the island's moth density (per m2) in `mothStep`; the volume-bug refill works per floor too.
The "window" lure (0857) at every link foot. Every second arena bug starts on a floor; hatchlings hatch on the parent's floor.
Drawing: `docs/vivarium/draw.js` (moved out of the vivarium page); each floor is baked once per turn/zoom into its own image,
floors behind/below the island are drawn before it, the rest after, each with its moths and bugs. The camera rises with the
watched bug's floor. Floor shore posts are left out where a bridge leaves the island.

**Runs** `node walk/web/floors_toy_eval.js ARM W0 4 120` (ARM floors | flat; worlds 1-16, 120 s each, whole arena, spider on).
Results in walk/web/results/v4..v7 (v4 = first fair flat arm). Final (v7, 16 worlds per arm):

| arm | food / world (all bugs) | bugs seen | crossings | drifts down | bugs that went up | deaths spider / pit / hunger |
|---|---|---|---|---|---|---|
| flat (no floors) | 79.4 | 105 | 0 | 0 | 0 | 32 / 27 / 0 |
| floors | 74.4 | 100 | 209 | 11 | 59 | 26 / 9 / 8 |

Bugs that spent most of the time up ate 8.6 each, some 12.2, never 13.9 (flat 12.1).

**Fixes on the way (each a failure first).** v2: bugs ate 18% less and almost never crossed (9 crossings in 8 worlds): shore posts
walled off every bridge, and nothing lured them. v3-v5: with the lure and half the bugs starting up, bugs up there ate 4 each
against 10-12: (a) a bug got stuck halfway up a terrace ramp, pinned by the terrace wall's posts (floors.js now leaves danger
points off along every link strip); (b) the floors were starved, because new moths and the volume bugs' refill went to the island.
Keeping each floor at the island's moth density fixed most of it (v7).

**Reading.** The floors work as places: 59% of bugs go up at least once, 209 crossings per 16 x 2 min, a few drift down. Food is
-6% overall (within world-to-world spread, 32-122 per world), pit deaths drop (pits are on the island only), hunger deaths rise
(0 -> 8): bugs stranded on a floor whose moths ran out. Next: a floor's lure could also show moths on the floor below (the drift
down as a way out), and the floors could carry their own small features (wood, a pond to drink).
