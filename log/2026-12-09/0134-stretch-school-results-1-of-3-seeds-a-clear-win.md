## 2026-12-09 01:34 — Stretch school: results, 1 of 3 seeds a clear win in the game


Results of the plan in LOG 01:5x (`walk/tentacle_toy/mirror/stretch.mjs`, 3 seeds × 100 generations, about 15 min each, cloud; logs `mirror/stretch_<s>.log`, results `mirror/stretch_res_single_<s>.json`).

**Check** (12 plans, mean tip error): shelf cell 0.237 m -> 0.108 / 0.085 / 0.111.

**Exams** (fresh targets, 30 each, median tip miss in cm, share within 10 cm):

| | left 0.8 | far 1.3 | far 1.45 | far 1.55 | near 0.35 |
|---|---|---|---|---|---|
| shelf cell | 17.9 (0%) | 26.3 (0%) | 28.9 (0%) | 26.9 (0%) | 18.5 (13%) |
| seed 1 | 7.0 (90%) | 9.8 (57%) | 11.6 (10%) | 13.4 (3%) | 8.3 (73%) |
| seed 2 | 4.4 (100%) | 7.7 (90%) | 6.8 (93%) | 8.8 (80%) | 5.0 (100%) |
| seed 3 | 7.9 (90%) | 6.8 (97%) | 6.2 (97%) | 7.0 (87%) | 14.6 (10%) |

**Game** (1 arm, solid, tip suckers >= 40 N; eaten per 2 min; `multi/onearm_runs.txt` c*):
- shelf cell, reach 1.45: 36.0 (16 games, 24.0-47.5)
- seed 2, reach 1.6: 47.8 (16 games, 45.5-50.0); reach 1.45: 43.5 (4 games)
- seed 3, reach 1.6: 37.8 (4 games); reach 1.45: 38.8
- seed 1, reach 1.6: 25.3 (4 games)
- 4 arms, seed 2, reach 1.6: 58.5 (4 games) vs 57.0 shelf.

**Predictions:** S1 (far < 15 cm on >= 2 of 3) **held** (3 of 3, though seed 1 is 10-13 cm). S2 (near and left no worse than +3 cm) **held** for left on all 3; near worse on none (seed 3 14.6 vs 18.5). S3 (game >= 36.0 at 1.6 m) **held for seed 2 only**: 1 of 3 seeds is a clear game win; seed 3 about equal, seed 1 worse. The exam does not predict the game well for seeds 1 and 3 (seed 3 is good far, poor near).

**Shipped:** seed 2's cell on the page (`CELL_STRETCH`, switch "Reach cell"), with reach 1.6 m; the old cell stays selectable at 1.45 m. Datasheet line in PARTS.md.

**Next:** more stretch seeds and screen them by the game, not the exam; a stretch school with the near range weighted (seed 3's weakness); the two-arm and feeding games still use the old cell.
