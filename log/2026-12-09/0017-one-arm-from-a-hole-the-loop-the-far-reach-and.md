## 2026-12-09 00:17 — One arm from a hole: the loop, the far reach and the tip (owner's screenshots)


Owner (23:55-00:12, two phone screenshots of the arms-from-holes game with one arm): (1) the arm crossed over itself into a loop near its hole while holding; (2) the arm "not idle, trying to reach but making a little hand instead of using the tip"; (3) "the tips should have more contact points ... they get the short end of the stick in the touch signal distribution. Or just have them wrap around the tip".

No design entry before the first runs (diagnosis of a game bug). Tool: `walk/tentacle_toy/multi/onearm.mjs` (new): the page's own `makeHoles` and `makeFeel` cut from `docs/tentacle/index.html`, squishy contacts, wrap grip, drum skin 2.5 cm, the page's stream; games of 120 s. All outputs: `walk/tentacle_toy/multi/onearm_runs.txt`.

**(1) Loop.** Arms collided with other arms and objects, never with their own segments. Crossed over itself (a non-adjacent segment pair intersecting in the side view): 7.0 / 16.4 / 6.9 / 18.2 / 17.6 / 17.6 / 9.8 / 9.0% of the time (seeds 1-8, 2 games each). Fix (`makeHoles` opts.selfSolid, page default on, switch "Own body"): each arm gets its own collision bit 1 << (16 + a), so its segments meet each other and never another arm. Crossed 0.0-0.1%. Eaten per 2 min, 1 arm, 16 games each: 22.4 passing through, 21.7 solid. 4 arms (4 games each): 38.5 vs 41.3.

**(2) Far reach.** Sinkers end on the floor: box 13 of 39 eaten (33%), big ball 11 of 49 (22%); small 82%, ball 73%, rod 66% (1 arm, solid, 8 games). The claim rule sent an arm to any object within 1.6 m (its full length) of its hole; at full stretch the reach cell (trained only to curl, hanging, 8 segments) curls the tip short of the target: the owner's "little hand". Hand-written fix (opts.reachR, page 1.45 m): 1 arm eats 25.6 per 2 min (16 games) against 21.7 at 1.6 m; 1.3 m gave 27.1. 4 arms solid + 1.45: 43, 47, 42, 43 (4 games, mean 43.8 vs 41.3).

**(3) The tip.** First touches by segment, 1 arm, 8 games (0 = root): segments 0-7 never; 8-12 about 6-13 each; 13 = 72, 14 = 66, 15 (tip) = 90 of 383. Fate of a catch by its touch segment: tip segment 15: 84 slipped off, 4 eaten; segment 14: 34 / 31; segments 8-12: 25 slipped, 135 eaten. The skin feels tip touches (8 of 90 unfelt, 3.4% overall), so it is the grip, not the sense.
- Tried (hand-written): let the bend cell take the last 3 / 4 / 5 segments for a tip touch (instead of only those below it, clamp n-2). Tip touches still slip (4-8% eaten); eaten 21.9 / 23.1 / 22.3 vs 24.4 (4 seeds × 2 games): no help.
- Tried: aim past the object (overshoot 0.15 / 0.3 m along the arm's last part). 26.4 / 26.6 vs 24.4: noise-level; tip still where most touches land and slip.
- Reading: the feel-then-grab school trained touches only 0.2-1.2 m from the base (segments 2-11 of 16, `tentfeel.SEGS`). The bend cell has never been taught a touch on segments 12-15, where 60% of the game's touches land. That is the owner's "short end of the stick".

**Next:** a mini school on shelf parts: ES on the field bend cell with touches on the outer segments (12-15) as well, through the drum skin (as `tentdrum_es.py`), then back into the game. Separately: a stretch school for the reach cell (far targets), the real fix for (2).
