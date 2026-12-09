## 2026-12-09 13:52 — Field fin cell: results


Design: log 13:45. Runs: `FIELD=1 SEED=1..3 STAGE=sup` then `STAGE=es` in `water/finschool.py` (cloud container, 3 in parallel).
Logs `water/results/fin_field_s*.log`.

**Teacher stage** (RMSE to 0.75 (y - 0.3 s) one tick late, 256 fresh sequences, 2 cloud draws per density):

| part | ½x | 1x | 2x | 3x |
|---|---|---|---|---|
| fin_sup_field_s1 | .044 | .037 | .042 | .033 |
| fin_sup_field_s2 | .040 | .047 | .043 | .035 |
| fin_sup_field_s3 | .039 | .031 | .037 | .032 |
| fin_sup_s1-3 (16 points, PR 66) | .14-.27 | .013-.043 | | |

½x as predicted (<= .08), 3/3 under the .10 bar everywhere; 1x a little less precise than the best 16-point fins.

**Evolution stage** (100 gens, course speed m/s on courses 901-903; hand glue and the 16-point fins re-run with today's code,
`STAGE=test`, since the drive's port rings are now even):

| | ½x | 1x | 2x | 3x |
|---|---|---|---|---|
| fin_es_field_s1 | 4.38 | 4.39 | 4.44 | 4.45 |
| fin_es_field_s2 | 4.28 | 4.36 | 4.46 | 4.45 |
| fin_es_field_s3 | 4.45 | 4.49 | 4.55 | 4.54 |
| fin_es_s1-3 (16 points) | 4.05-4.21 | 4.51-4.56 | 4.26-4.44 | 4.22-4.49 |
| hand glue | 3.79 | 4.13 | 3.88 | 3.76 |

3/3 meet the bar (>= 0.9 x hand at 1x-3x); better at ½x-3x, ~0.1 m/s slower at 1x.

**In the pond: worse** (food/min, fish, 3 eye mixes x 4 worlds = 12 per cell; `water/results/density_fish_{ffin,oldfin}_w*.json`):

| worlds 6000-6003 | ½x | 1x | 2x | 3x |
|---|---|---|---|---|
| field fins s1 / s2 / s3 | 22.2 / 23.2 / 20.3 | 25.0 / 24.8 / **16.6** | 25.9 / 25.6 / 18.4 | 27.1 / 25.8 / 16.3 |
| 16-point fins s1 / s2 / s3 | 20.8 / 19.8 / 22.1 | 28.8 / 29.1 / 28.0 | 26.8 / 27.8 / 22.8 | 26.7 / 25.7 / 23.2 |

Worlds 5000-5003 the same picture (field 1x 21.5-25.1 vs 28.4-33.3). Field fins swim as far (380-430 m) but have worlds with < 10 food
at every density (seed 3: 4-6 of 12). Octopus (fin seed 1): field 8.5-9.2 vs 8.1-9.2, no difference.

**Why** (static response at 1x, y = 0, steer s held 30 ticks): the ES gave the field fins a constant bend OFFSET (s3 -0.056 to -0.069,
s2 +0.035; 16-point fins <= .003; field sup parts .001) and a steeper steer slope (-0.17 to -0.22 vs -0.15). A fish with an offset swims
a curve. The course reward closes the loop on the true heading every tick, so an offset costs it almost nothing; in the pond the eye-steer
loop is slower and the fish circles past food. The field form gives ES more freedom (the base harmonic moves every point at once).
The course was the wrong judge for this failure. The sup field parts have no offset.

Fix tried next, an operation (no training): **mirror pair** (`FINMIRROR=1`): each joint also runs the cell on (-y, -s) and bends by half
the difference, so the bend is odd and any offset cancels.

**Mirror pair: no help** (`FINMIRROR=1`, worlds 6000-6003, 12 per cell): field fins s1 22.7 / 21.8 / 27.6 / 26.9, s2 24.4 / 22.6 / 21.3 / 26.4,
s3 19.8 / 17.4 / 15.8 / 19.1 (½x / 1x / 2x / 3x); 16-point fins with the mirror 20.5-22.6 at ½x, 28.0-29.6 at 1x (unchanged).
So the offset is not the cause.

**Teacher-stage parts in the pond** (no ES, worlds 6000-6003, 12 per cell): field fins 14.8-17.1 at ½x, 18.4-20.8 at 1x; the 16-point
fin_sup_s1 16.6 / 21.3. **The field fin is as good as the 16-point fin before evolution.** The evolution stage lifts the 16-point fins to
28-29 food/min in the pond but the field fins only to 17-25: same reward, same settings, different result. The course reward (speed along
a heading, with the true heading error fed in each tick) does not measure what the pond needs (turning on the eye's slower, noisier
steer), and the field form lets ES move further in directions the course does not punish (offset, steeper steer, both larger than the
16-point fins'). The 16-point fins were lucky that their ES stayed close.

**Against the predictions:** teacher stage right (½x .04); course speed right (½x 4.3-4.45); pond wrong (½x 20-23 against >= 25, 1x
worse by 4-12). **Not adopted**: the water creatures keep fin_es_s1-3. Parts kept on the shelf as `fin_sup_field_s1-3` (meet their
teacher bar) and `fin_es_field_s1-3` (meet the course bar, fail in the pond; marked held).

Next for this line: an ES whose judge is the pond itself (eye-steer loop, food), or the course with the eye's lag and noise put in;
not started (owner's call whether the water ½x is worth it now).
