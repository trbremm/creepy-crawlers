## 2026-12-13 03:29 — Grown with live tuning, the toddler becomes an adult that balances on its own senses


Follows the prediction in LOG 2026-12-13 02:50 (`biped/growth_live.py`). Runs: `python biped/growth_live.py --seed S --gens 6 --out biped/results/growth_live_sS.json`, S = 1, 2, 3 (about 35 min each, 3 in parallel).

Recovered / 16 on fresh worlds (900000-900007 x 2 sides, kick x3). "own" = gains of that step + body sense re-learned at that size + pressure velocity, nothing ideal in the COM path. "last size's sense" = same gains, the map from the step before. "pos + ideal vel" = same gains, sensed position, ideal velocity (a control: the gains co-adapt to the felt velocity).

| seed | g = 0 | .25 | .5 | .75 | 1 (adult) |
|---|---|---|---|---|---|
| s1 own | 16 | 16 | 16 | 16 | **15** |
| s1 last size's sense | - | 16 | 8 | 16 | 0 |
| s2 own | 14 | 5 | 8 | 0 | **8** |
| s2 last size's sense | - | 0 | 5 | 6 | 0 |
| s3 own | 0 | 8 | 12 | 16 | **16** |
| s3 last size's sense | - | 0 | 0 | 11 | 8 |
| pos + ideal vel | 0-9 at every cell, all seeds |||||

**Against the prediction.** s1 >= 12 at every size: yes (15-16). s2 >= 8 as an adult: yes, just (8), but it is erratic (0 at .75). s3 "stays low": wrong. It never learned on the toddler (0/16) and learned while growing, 8 -> 12 -> 16 -> 16. Previous-size map worse by >= 4 at .75 and 1: yes for s3 at both, s1 at the adult (15 vs 0), s2 at the adult (8 vs 0); no for s1 at .75 (16 vs 16) and s2 at .75 (0 vs 6). Adult total: own senses with live tuning 39/48, against 0/48 last night for gains frozen at the toddler with the sense re-learned (LOG 02:45) and 0/0/8 here with the previous size's sense.

**What it teaches.** This is the owner's idea working end to end on the toddler's own senses: school the toddler, then grow in steps, and at each step re-learn the body sense (with a parent's hand, the scaffold, holding) and keep tuning the gains a little. The adult then balances on its own felt weight position and felt velocity for two of three seeds (15, 16) and half the time for the third. Both kinds of tuning matter: the old sense on the new body fails (adult 0, 0, 8), and the gains that last night were frozen at the toddler failed every grown body. The surprise is seed 3. The toddler body was too hard for it, but the slightly larger bodies were easier, and the gains it learned there carried up. "Hardest first" is not always the best start; for a school that cannot crack the hardest body, growing helps.

**Still scaffolds.** Pelvis tilt (sense input), sole loads in the servo, the support law and its hand sums, and the practice routine's parent's hand. The gains no longer work with an ideal velocity: they are tuned to the felt one.

**Next.** Verify the energy thread's adder-scale lead with this harness (running), then put the shelf adders back into this live-grown board.
