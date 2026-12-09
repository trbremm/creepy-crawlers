## 2026-12-09 01:11 — The tip: school failed, rule cannot, stronger tip suckers fix it


Results of the plan in LOG 00:2x (tip school) and what followed. Cloud.

**Tip school** (`TIPS=1 ... tentdrum_es.py es`, ESLR 0.002, 30 gens, 3 seeds; logs `results/feel/logs/tdrum_es_<s>_tip.log`): check 1.16 -> 1.17 (seed 1), 1.09 -> 1.22 (seed 2), 1.17 -> no gain (seed 3, best = start). Fresh test (`tipboards`, 300 touches from 0.2 m to the tip, 16 segments, skins 1-3 at 2.5 cm; `results/feel/tdrum_tipboards.json`):

| cell | old: segs 12-15 / 2-11 | tip-schooled: segs 12-15 / 2-11 |
|---|---|---|
| 1 | 9-11% / 89% | 6-8% / 89-91% |
| 2 | 2-3% / 84-87% | 8-10% / 91-93% |
| 3 | 5-6% / 86-88% | same (no gain) |

T1 (old cells hold far less at the tip) **held**, strongly. T2 (+15 on the tip, 2 of 3) **failed** (+0 to +7).

**Can any curl hold the tip?** `walk/tiprule.py` (`results/feel/tiprule.json`): the hand-written scale rule on the 93 tip touches, curl window shifted up by BACK: BACK 0: segs 12/13/14/15 hold 3/27, 0/26, 0/23, 0/17; BACK 0.1 m: 13/27, 2/26, 0, 0; BACK 0.2: 8/27, 1/26, 0, 0. Mid touches lose with the shift (82% -> 60% -> 15%). In this grab world (suckers off) the last three segments cannot hold by curling at all.

**Operation tried in the game:** aim with the point 3 or 5 segments above the tip while reaching (opts.aimUp): eaten 22.4 / 21.9 vs 24.4 (4 seeds × 2 games); touches still land at the tip.

**The body (owner: "the tips get the short end of the stick"):** the adhesion gains in the tentacle model fall from 282 N (root) to 3.7 N (tip): 282, 244, 209, 178, 150, 125, 104, 85, 68, 53, 41, 31, 22, 14, 8.5, 3.7. opts.tipGrip G: no sucker weaker than G. 1 arm, solid, reach 1.45, games of 120 s (`multi/onearm_runs.txt`, g40 / g100 / t):

| | eaten per 2 min | tip-segment catches eaten |
|---|---|---|
| tapered (as before), 16 games | 25.6 (22.5-30.5) | 4 of 90 (8 games) |
| no sucker < 40 N, 16 games | 36.0 (24.0-47.5) | 51 of 64 (8 games) |
| no sucker < 100 N, 8 games | 35.5 (16.5-48.5) | 47 of 50 |

4 arms, 4 games: 57.0 (58, 58, 59, 53) vs 43.8. Let go 1-1.5 per game, knocked away 0.

**Reading.** The owner's guess was right, and it was the body: the tip had a sucker 76 times weaker than the root's, sized for the load each segment carries, not for where touches land. 40 N (segment 11's) on the page by default, switch "Tip suckers". Learned parts unchanged. The feel-then-grab game has suckers off and is unaffected.

**Next:** the stretch school for the reach cell (the "little hand" at full reach); with strong tip suckers the 1.45 m limit may be worth re-testing.
