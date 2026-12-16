## 2026-12-13 05:25 — Seed 2's dips are the school drifting, not the sense: keep the best gains so far


Follows LOG 2026-12-13 (entry "Own senses, shelf adders and growth together"). Coordinator 05:22 (person asleep): carry on with the seed 2 dip.

**Diagnosis.**
- Sense error at each step (lift, `single_stance_error`, 2 worlds x 2 sides) does not track the dips: seed 2 at .75 has .006-.013 L and recovers 4/16; seed 3 at .75 has .012-.023 L and recovers 16/16.
- Cross test (`/tmp/cross.py`): every stage's gains, tested at the dip size with that size's own sense, hand sums, 16 fresh starts. At g = .75, seed 2's gains from stage .25 recover 16/16; its own .75 gains and its .5 and 1 gains recover 4/16. Their falls come at 18-20 T, during the shift back. At g = .25 every set gets 0-8, failing around 13 T (lowering the foot). Seed 1, for contrast, recovers 16/16 at .75 with every stage's gains.
- So the school drifted: 6 generations of antithetic ES on 4 worlds (training scores .58-.81 for seed 2) can step to gains that are worse than a set it already had.

**Fix (scaffold-free, lean).** Memory of skills: after each size's school, test the new gains and every earlier step's gains on 6 selection worlds x 2 sides (700000+, not the test worlds), and keep the best. `growth_live.py --keep`.

**Prediction.** Seed 2 with --keep: >= 12/16 at every size on own senses and >= 48/64 on parts at the adult. Seeds 1 and 3 do not get worse (+-2). **Would change my mind:** if keep picks the old sets and they still fail at .25, the problem at .25 is the body, not the school.

**Results** (`python biped/growth_live.py --parts --keep --seed S --gens 6 --out biped/results/growth_live_keep_sS.json`, S = 1, 2, 3; tests on fresh worlds 900000-900007 x 2 sides; parts = shelf adder fsum_L1H3_sS at ½x/1x/2x/3x, scale 2).

| seed | g | kept set (of stages so far) | own senses /16 | parts /64 (before, no keep) |
|---|---|---|---|---|
| 2 | .25 | 1 (its own) | 8 (8) | 32 (17) |
| 2 | .5 | 0 (toddler) | 8 (12) | 32 (58) |
| 2 | .75 | 0 (toddler) | 16 (4) | 61 (34) |
| 2 | 1 | 0 (toddler) | 8 (8) | 31 (31) |
| 1 | all | 0 (toddler) every time | 15-16 | 63-64 |
| 3 | all | 0 (toddler) every time | as before | as before |

- **Prediction failed for seed 2**: the three-quarter dip is gone (16/16, 61/64), but the half size got worse (8 vs 12) and the adult is unchanged (8/16, 31/64). Seeds 1 and 3 unchanged.
- **Selection almost always keeps the toddler's gains** (8 of 8 real choices for seeds 1 and 3, 3 of 4 for seed 2: 11 of 12). After the toddler, the 6 ES generations per size never beat the toddler set on selection worlds. This repeats the 12-12 lesson from a new angle: school the smallest body, then grow it with the gains frozen and only the sense re-learned.
- **Seed 2's 8/16 is one side, every time** (`/tmp/sides.py`, stored theta and map per row): left 8/8 at every size, right 0/8 at .25, .5 and 1 (8/8 at .75). The same gains recover both sides on the toddler, so the school is not the cause; the falsifier fired.
- Right-sole sense error during the lift (`single_stance_error`, world 900000, RMS in L): seed 2 right .025 / .015 / .018 / .038 at .25 / .5 / .75 / 1, left .008-.015. Worse on the right at .25 and 1, but not at .5, where it still fails. So RMS error alone does not explain it; a bias in a particular direction may. Seed 1 is .005-.02 on both sides.

**Corrects my diagnosis above:** the cross test pooled the sides. Seed 2's dips are a one-sided failure of the grown body on its re-learned sense, not ES drift (keep removed drift and the right side still fails).

**Next:** at g = 1, seed 2: swap only the right-foot rows of the map for the ideal relation (or seed 1's map) and see whether the right side recovers; look at the sign of the right map's bias during the lift; check whether the practice gave the right foot less one-foot time.

**Correction (same session, after PR 258).** In `--keep`, pool index 0 is the NEW gain set (`pool = [theta] + earlier rows`), not the toddler's. So "chosen 0" means the school's fresh set won: **11 of 12 choices kept the new set**; only seed 2 at .25 went back (to the toddler's set). Keep changed almost nothing, and seed 2's better .75 is run-to-run ES variation after that one different choice. The claim above that "selection keeps the toddler's gains" is wrong; the site said so in PR 258 and is corrected in the next PR.

**Seed 2's one-sided misses are the left-foot sense** (`/tmp/swap.py`, `/tmp/bias.py`, stored theta and maps, worlds 900000-900007, right lift = standing on the left foot):
- g = .5: own map 0/8; seed 2 map with left-foot rows (rows 0-1) from seed 1's map at the same size 8/8; all of seed 1's map 8/8.
- g = 1: own 0/8; left rows swapped 8/8; all seed 1 8/8.
- Signed sense error on the left foot during the lift (9-13 T, world 900000, g = 1, in L): seed 2 dy -.047 (sd .024), dx -.010; seed 1 dy -.007, dx -.011. A lateral bias of about 5% of a leg.

**Next:** why that bias forms (practice seed 8000+10s+k; check how long the left foot carries the weight alone in practice) and a self-check: on one foot, held still, the weight should sit over the sole's pressure centre; when the sense disagrees, practise more on that foot (BOLT's surprise reopens learning).
