## 2026-12-09 17:26 — Effort into fatigue: hilly meadow, effort body layer, counter fed by the drive copy (design, predictions)



Owner 12-09 17:23 "do it" to the next steps of LOG 16:38 (effort into the decision volume's fatigue; effort for the critters on ramps).

**World** (`decide/meadow.py` HILLS=1, `decide/effort_body.py`): 4 round hills (70%) or hollows per world (height ≤1.4, width 2.2, grades
up to ~.4); ground speed = drive (1 − KG g), KG 1. **Effort body layer** between the brain's speed command and the motor: the shelf
effort cell `effort_lp94_s<seed>` (probe-calibrated, batched over worlds, density EM) low-passes u = clip(1.2 g + 0.5 (asked − ground
speed), ±.5); drive = asked × clip(1 + 1.6 E, .4, 1.8). The body's fatigue is paid for the **drive**, not the ground speed (flat meadow,
no effort: identical to the old meadow, checked: 32 worlds, same numbers to 4 decimals). New senses: `grade`, `drive` (efference copy).
**Counter** (`integrator.Drives`): FEED=speed (old: UP spikes from the speed sense) or FEED=drive (from the drive copy).

**Arms** (hand gate board, counted drives twoway_s<seed>, fresh worlds 9000-9255): none/speed, none/drive, part/speed, part/drive,
hand-low-pass/drive; seeds 1-3 at 1x; none/drive and part/drive also at 2x, 3x. `decide/effort_meadow.py`.

**Predictions** (from a 64-world look: none .093 / part+speed .171 / part+drive .065 fatigue RMSE): (a) counting the drive brings the
counted fatigue back to the flat meadow's precision (≤ .07) and counting speed with effort on does not (> .12), 3/3 seeds; (b) fewer
exhausted seconds with part/drive than part/speed; (c) points: no clear gain from effort (it brakes downhill where speed was free).

## Results (added at the end of the work)

**Meadow** (`decide/results/effort/meadow_*.json`, `summary.md`; hand-rule board, counted drives twoway_s<seed>, worlds 9000-9255, 3 seeds per row):

| effort | counter fed | m | points (seed range) | exhausted s | fatigue RMSE | v up / flat / down |
|---|---|---|---|---|---|---|
| none | speed (old) | 1 | 7.66 (6.82-8.54) | 11.2 | .093 | .60 / .79 / .98 |
| none | drive | 1 / 2 / 3 | 7.26 / 8.25 / 8.21 | 9.8 / 5.6 / 4.1 | .066 / .067 / .062 | .60-.63 / .80-.83 / 1.00-1.04 |
| cell | speed | 1 | 7.28 (5.83-8.34) | 17.1 | .161 | .71 / .76 / .66 |
| cell | drive | 1 / 2 / 3 | 7.30 / 7.92 / 7.77 | 9.9 / 7.5 / 5.2 | .066 / .066 / .062 | .76-.79 / .79-.82 / .70-.73 |
| exact low-pass | drive | 1 | 7.61 (6.33-8.27) | 10.4 | .066 | .73 / .79 / .76 |

Against the predictions: (a) yes, 3/3 seeds (drive .062-.067 in every arm; speed with effort .16); (b) yes (9.9 vs 17.1 s at 1x);
(c) yes, no clear points gain (seed spread ±0.8 is larger than any arm difference). Effort evens the ground speed as designed.
Note: with no effort, counting the speed is also wrong on hills (.093): the body pays for the push, which the ground speed hides.

**Critters toy** (`walk/web/page.html`: every bug carries the effort cell, seeds 1-3 by bug, baked 1x, JS = Python 9.7e-6 over 3 x 300
ticks, `node docs/style/effortcell_test.js`; felt grade = height gained over ground covered on relief, ramps and stairs; push D in 1-1.8,
no braking; cost: hunger + 0.5 (D² − 1) times its rate). `node walk/web/floors_toy_eval.js floors 101 16 120 <eff> [cost]`, fresh islands
101-116, 120 s: food per island 81.0 (off) vs 76.6 (on; paired −4.4 ± 6.7, 6 of 16 better) vs 72.9 (on, no food cost; −8.1 ± 7.5);
ramp/stair crossings 1.00 → 1.14 per bug, floors visited 1.31 → 1.45, mean push 1.10. **No gain: effort stays OFF in critters**
(`?effort=1` turns it on; the Needs card shows an effort bar). Slopes are not what limits the critters' food.

**Toys.** `docs/decide/`: "Ground" switch (hills + effort default / hills, no effort / flat), contour hills in the pyrography style, the
bug and food lifted onto the hills, grade and effort gauges; brain.js counts the drive copy when the body sends one (`node
decide/toy_test.js` still 1.6e-4 on the flat reference). JS effort cell `docs/style/effortcell.js` (+ `_parts.js`, `_test.js`,
from `biped/export_effort_js.py`).

**Next.** Make the rest gate read effort directly (rest before a climb?); a hill-aware forager (avoid climbs when tired) would turn the
effort level into a choice; effort for the biped's arms thread; critters: effort may matter only with heavier terrain (steeper ramps).
