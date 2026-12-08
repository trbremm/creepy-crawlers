## 2026-12-09 00:40 — Terrain arena: results (trials 5 arms x 3 valleys x 3 seasons; evolution 3 seeds x 40 gens + control)


Follows LOG 2026-12-09 00:15 (design and predictions).

**Runs** (node, this container, 1 process per run, 4 at a time):
- Trials: `node docs/terrain/trials.js W 3 ARM 1.5` for W = 1-3, ARM = none, 1, 2, 3, exact. Raw: `docs/terrain/results/trial_w*_*.json` (per bug: food, drowned, crossings, bridge crossings, blocked ticks, where it drowned).
- **Change made mid-way (forking path, said plainly):** the first shore runs (eye sees water AND cliff edges; files `*_v1cliff.*`) cut drownings only by a third (exact adder: by half) and cost a fifth of the food. Control `1_g0` (adder in the path, danger gain 0) ate as much as no shore (4.84 vs 4.57), so the cost came from the avoidance, not from the trained adder. Tuning on a separate valley (seed 1005, 2 seasons, exact adder; `results/tune/`): water only at 4 m, gain 1.5 drowned 1.5 and ate 4.04 against 7.5 / 3.75 with no eye; seeing cliffs too, or 2.5 m, or gain 0.75 did worse or cost food. So the default is now **water only** (`dangerCliff: 0`, `seeD: 4`), and the test valleys 1-3 were re-run with it. The "none" arm needed no re-run.
- Evolution: `node docs/terrain/run_node.js S 40` for S = 1, 2, 3, and a control `node docs/terrain/run_node.js 1 40 startShore=0 pShore=0` (no danger eye allowed). Raw: `docs/terrain/results/evo/`.
- Summary: `python docs/terrain/summary.py` (also writes `docs/terrain/results.js` for the page).

**Trials** (the same 24 eye-ring bugs; per valley the mean of 3 seasons of 60 s):

| arm | food per bug (w1 / w2 / w3) | drowned of 24 per season | crossings (by bridge) | time blocked by cliffs |
|---|---|---|---|---|
| No danger eye | **4.57** (4.85 / 4.38 / 4.50) | **9.1** (7.0 / 10.3 / 10.0) | 3.8 (2.2) | 16% |
| Danger eye, adder seed 1 | **4.55** (4.61 / 4.50 / 4.53) | **1.7** (1.7 / 1.7 / 1.7) | 4.6 (3.7) | 21% |
| Danger eye, adder seed 2 | **4.23** (3.58 / 4.43 / 4.68) | **1.6** (1.0 / 1.3 / 2.3) | 5.6 (4.4) | 23% |
| Danger eye, adder seed 3 | **4.46** (4.85 / 3.40 / 5.12) | **0.9** (0.3 / 0.3 / 2.0) | 3.7 (3.0) | 23% |
| Danger eye, exact adder (control) | **4.39** (4.07 / 4.50 / 4.60) | **1.0** (0.7 / 0.7 / 1.7) | 7.1 (5.3) | 23% |
| v1: eye sees water and cliffs, adder 1 | **3.55** (4.33 / 2.51 / 3.79) | **6.1** (6.0 / 7.0 / 5.3) | 8.4 (5.4) | 6% |
| v1: water and cliffs, exact adder | **3.56** (4.11 / 2.79 / 3.76) | **4.2** (4.0 / 4.3 / 4.3) | 7.1 (4.8) | 8% |
| v1: adder in the path, gain 0 | **4.84** (5.56 / 4.54 / 4.43) | **8.6** (7.7 / 9.3 / 8.7) | 2.0 (1.4) | 18% |

**Evolution** (generations 0-4 → last 10):

| run | gens | danger eye share (gens 0-4 → last 10) | eye ring share | drowned / 24 | food per bug | bridge crossings | gain (last 10) |
|---|---|---|---|---|---|---|---|
| s1 | 40 | 8% → **92%** | 32% → 95% | 13.0 → **1.3** | 3.27 → 4.41 | 1.2 → 5.5 | 2.47-3.37 |
| s2 | 40 | 9% → **74%** | 50% → 93% | 8.0 → **4.5** | 5.21 → 5.50 | 5.4 → 4.7 | 3.08-3.71 |
| s3 | 40 | 31% → **78%** | 66% → 93% | 7.0 → **3.1** | 4.97 → 5.95 | 3.4 → 4.2 | 1.62-2.03 |
| noshore_s1 | 40 | 0% → **0%** | 67% → 95% | 10.4 → **9.7** | 3.71 → 5.39 | 4.0 → 2.7 | - |

**Against the predictions:**
1. ✓ (water-only eye) Drownings fall by 81-90% against no eye, for every adder seed, on all 3 valleys (9.1 → 0.9-1.7 of 24 per season; each valley 0.3-2.3 vs 7.0-10.3). ✗ for the first version (water + cliffs): only -33% with adder 1.
2. ~ Food: 93-99% of no eye (4.23-4.55 vs 4.57). Adder 2 at 92.5% misses the ≥95% bar. No gain: the 36 pellets are shared, so the 7-8 extra survivors per season eat from the same supply (total food eaten per season about the same).
3. ✓ More crossings by bridge: 3.0-4.4 per season with the eye (exact 5.3) against 2.2 without; crossings in all 3.7-5.6 vs 3.8 (adder 3 no more crossings, but a larger share by bridge). The fear that the eye would refuse bridges did not come true: water on both sides of a 4 m deck still leaves the way ahead dark.
4. ✓ Trained adders within 10% of the exact adder on food (4.23-4.55 vs 4.39); drownings 0.9-1.7 vs 1.0 (small counts).
5. ✓ The danger eye spreads to 74%, 78%, 92% of the population (last 10 generations) in 3 of 3 runs, from 8-31% in gens 0-4; drownings fall to 1.3-4.5 while the no-eye control stays at 9.7. ~ The eye ring also spreads in the control (67% → 95%), so its rise is not caused by the danger eye.

**Odd / caveats:** season scores are noisy (one control season had a mean of 0.71: the bloom far from everyone); elites are not re-scored. Bugs spend 16-23% of their ticks pushing against cliffs (mostly the valley wall): the cliff is only a block, and nothing senses it now. Berries on the hilltop: 10-18 of the 82-123 pellets eaten per season (12% of new pellets are berries, so the hill is visited about as often as chance); the hill (slope ≤ 0.55) slows but never blocks. The evolved danger gain drifts up to 1.6-3.7 (started 1.5).

**Page:** `docs/terrain/` (map with relief shading, flowing water, plank bridges, bloom tint; click a bug to see its food arrow, its away-from-water arrow and the sum it steers by), landing button, journal line.

**Next:** fish/crab/octopus from the water thread into the river once that branch lands (the river is ready for swimmers); a feeler-based cliff sense (the antenna cell) so bugs stop pressing into walls; gaps for the grasshopper.
