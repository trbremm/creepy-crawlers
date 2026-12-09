## 2026-12-09 09:14 — Decision volume: a selector cell on scaffold drives (design and predictions)


Owner 12-09 09:05: "Can we train an integration volume with handwritten inputs?" (via the project chat: hand-written drive and memory
signals as scaffolding for the parts that do not exist yet; real shelf senses; ports designed so trained drive and memory parts can
replace the scaffolds later with no retraining; no overfitting: fresh worlds, densities, seeds). Action selection in the cognition
backlog (item 7), asked for now. Background: the blend-vs-switch lab (log 2026-12-05 21:53): a blend of skills works only when every
skill is quiet outside its moment. A drive-gated blend makes skills quiet by internal state, not by what they see.

**World** (`decide/meadow.py`, new): a dot bug on a disc (R 8 m), 5 food items, one spider (wanders; chases within 4 m at 0.8 m/s for
6 s, then rests 5 s; the bug's top speed is 1.0 m/s). Body states: energy (-1/50 per s, +0.35 per food; 0 = starved), fatigue
(+1/45 per s at full speed, -1/12 per s when still; 1 = exhausted, speed capped at 0.3 until it falls under 0.4). 120 s days.
Points = food - 5 x dead. Dot body (hand glue): turn rate 3 x angle of the arrow, speed = command.

**Board** (`decide/choose.py`, new). Senses from the shelf: the mirror-paired bearing eye `chi_mirpair_s1` (N 24) on a food ring and on
a spider ring (gain 9); fear = shelf `hold_d97_avg_s1` (mirror pair) on the danger arrow's length. Skills: forage = food arrow + (0.3, 0),
flee = danger arrow through a half-turn seam, rest = speed 1 - g_rest.
**Scaffolds** (hand, labelled): hunger = 1 - energy; fatigue = the body's fatigue; held = a rest latch (on above fatigue .75, off below
.15), the memory slot. **The new part, the selector**: cell [F(hunger, fatigue), P, F(fear, held)], slice 1's whole arrow =
(g_flee, g_rest). Teacher (scaffold): g_flee = sig(12 (fear - .2 - .35 hunger)), g_rest = sig(10 (fatigue + .5 held - hunger - 2 fear - .4)).
Gating: exact (v = v_F + g_flee (v_X - v_F)), or by shape with shelf parts only (number-to-angle `nangle_avg3x_s2`, two opposite twist
joins, three arrow adders `sum_avg_s*`), as the fly's brake.

Teacher constants: picked from 6 variants on worlds 5000-5063 (points 5.7-7.4; chose the best, 7.44). All results below are on fresh
worlds 9000+ (never used for choices).

Smoke check on worlds 5000-5031 (32 worlds, before the choice above): blend 5.0 / 5.8 points (exact / shelf eye), caught .66 / .56,
exhausted 41-42 s; hand selector 4.2 / 6.3, caught .25 / .19, exhausted 1-19 s, but starved more (.34 vs .19).

**Selector school** (`decide/select_school.py`): half the batches recorded drives from meadows (worlds 100-291; drivers hand, blend,
random slow gates), half synthetic drive lines. Averaged links, density 1x for 300 steps then 0.5-3x, jitter 0.05, 3,000 steps,
seeds 1-4. Bar: RMSE <= .08 and choice agreement >= .95 at 1x-3x on fresh recorded (worlds 9000-9063) and synthetic drives.

**Predictions** (before any training):
1. The selector is a sum-in-a-squash job (like override, which passed 3/3): >= 3 of 4 seeds meet the bar at 1x-3x; ½x worse (> .1).
2. In the meadow (fresh worlds 9000-9255, 256 worlds per arm): hand selector beats the blend by >= 1 point and halves the catches;
   blend exhausts itself (> 30 s exhausted per day).
3. Trained selector with exact gating within 10% of the hand selector's points in >= 3/4 seeds at 1x; at 2x-3x within 20%.
4. Trained selector with shelf gating (all parts): above the blend in >= 3/4 seeds, below the exact-gated board (the gating chain adds
   3-4 ticks of lag; fleeing late costs catches).
5. Next, if 3 holds: careful ES on the outcome (selector only, everything frozen) may beat the hand teacher; I expect a small gain
   (< 10%), mostly on starvation.
