## 2026-12-09 00:18 — Tip school: the bend cell taught touches out to the tip, design and predictions


Follows LOG 00:17 (owner: "have them wrap around the tip"). A mini school on shelf parts: drum skins 1-3 frozen, the port slice, the field bend cells `tfield_bend_<s>_es_2_best` as the start.

**School:** `TIPS=1 SEED=<s> PROCS=2 ESLR=0.002 python walk/tentdrum_es.py es` -> `runs/tdrum_bend_<s>_es_tip(_best).pt`. As the drum-field school (LOG 23:4x, ESLR 0.002) but touches anywhere from 0.2 m to the tip (segments 2-15 of 16; 3-11 of 12), drum skin seed 1-3 and spacing 1.25-5 cm drawn per touch, port at once, sizes 12 and 16, 30 generations, best on a 60-touch check set.

**Test:** `TIPS=1 python walk/tentdrum_es.py tipboards`: 300 fresh touches (seed 88_816) from 0.2 m to the tip, 16 segments, skins 1-3 at 2.5 cm, old vs tip-schooled cells 1-3, held by touched segment. Then the game (`multi/onearm.mjs`, 1 arm, 8 games): tip-segment catches eaten vs slipped.

**Predictions.**
- T1: old cells on tip touches (segments 12-15) hold far less than on 2-11 (expect < 50% vs 85%).
- T2: the tip school lifts segments 12-15 by >= 15 points on >= 2 of 3 seeds, and costs segments 2-11 at most 3 points.
- T3: in the game, tip-segment catches eaten rise from 4 of 90; I expect some gain but small (< 25%): the hanging press is not the game's swinging touch.
