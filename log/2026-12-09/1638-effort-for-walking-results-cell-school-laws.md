## 2026-12-09 16:38 — Effort for walking: results (cell school, laws, fresh ramps on shelf adders, toy)



Follows the design entry (LOG 2026-12-09 15:22). Cloud container, 4 cores. All result files in `biped/results/`.

**Code.** `biped/world.py` slope (gravity tilt, may depend on x) and load; `run.py` passes them and an `effort` object; `brain.Walk` gets
E and knobs KE_P/KE_A (up), KE_PD/KE_AD (down), KE_V (all 0 by default: old board unchanged; old toy runs re-recorded identical).
New: `biped/effort.py` (effort layer: hand / noisy / part / loop), `effort_cell.py` (cell school, test, runtimes, `ECAL=probe`),
`effort_gains.py` (ES on the law), `effort_eval.py` (fresh-ramp tests). Toy `docs/biped/` (5 new runs, bent floor, effort meter).

**1. Effort cell school** (`SEED=1,2,3 python biped/effort_cell.py`, LAM .94, 3000 steps, ~2 min each). RMSE to the late teacher:

| seed | ¼x | ½x | ¾x | 1x | 2x | 3x | ready |
|---|---|---|---|---|---|---|---|
| 1 | .177 | .046 | .030 | .027 | .027 | .026 | yes |
| 2 | .124 | .058 | .040 | .038 | .039 | .039 | no (½x) |
| 3 | .130 | .032 | .030 | .023 | .022 | .024 | yes |

Worst start (random states) gives the same RMSE; 63% step time 13-16 ticks (teacher 16). Steady output for u = ±.5 is only .39-.44: the
top is compressed (prediction c: yes, 2/3 at every density, 3/3 at 1x-3x).

**2. Laws.** v1 = shortfall-only integrator, ES on LAM, K, KE_P, KE_A, KE_V (`effort_gains_v1_s1.json`): on worlds 950-952 no better than
no effort (ramps +3/+5/+6°: .09/.03/.01 vs .15/.00/.01 m/s) and more downhill falls (3/6 vs 1/6 at −8°). **Failure.**
v2 = felt slope fed forward + shortfall (u = CS slope + CE e). Hand start CS 5, CE .3, KE_P .6, KE_A .4, KE_PD .6, KE_AD .2, KE_V .3 from
the oracle and a feed-forward grid (worlds 900-901, 950-952). ES (noisy low-pass: gain .85-1, noise .03; 30 gens, 6 worlds/gen; seeds 1-3,
~10 min each) drifted (CS 7.2-9.5, KE_PD .56-1.33). Selection worlds 940-944, slopes −8..+7°, loads 0/8, commands .6 and .4: falls of 160
runs: hand start 4, ES s1 18, s2 21, s3 13; climb similar. **The ES did not beat the start; the start is the law** (`results/effort_law.json`).
Prediction a: partly (the law works, the gain school did not find it).

**3. Fresh worlds 960-965, exact sums** (`effort_eval_final_exact.json`; v on the ramp m/s, cmd .6; 6 worlds × 2 loads; cell and loop × 3 seeds):

| arm | −8° | −4° | 0° | +3° | +5° | +6° | falls |
|---|---|---|---|---|---|---|---|
| none | 1.20 | .91 | .48 | .14 | .00 | .01 | 2/72 |
| hand law | .81 | .66 | .50 | .36 | .66 | .66 | 1/72 |
| cell | .85 | .63 | .51 | .47 | .44 | .42 | 8/216 |
| cell + probe | .78 | .58 | .51 | .45 | .51 | .51 | 5/216 |
| adder loop | .84 | .61 | .63 | .61 | .53 | .39 | 9/216 |

All falls are loaded (8 kg) descents. Adder loop by seed at +6°: .06 / .54 / .45 (seed 1 stalls; it also runs 1.01 m/s down 8°): it works
on average but its seeds disagree. Prediction d (loop fails): **no**, it works about as well on average.

**4. Fresh worlds 960-963 on shelf adders** (board = adders sum_avg_s{seed} at density m, cell seed = adder seed; 4 worlds × 2 loads × 3
seeds = 24 per cell; `effort_eval_final_parts*.json`):

| arm | m | −8° | −4° | 0° | +3° | +5° | +6° |
|---|---|---|---|---|---|---|---|
| none | 1 / 2 / 3 | 1.18 / 1.19 / 1.23 | .91 / .86 / .89 | .50-.57 | .11 / .08 / .13 | .01 / .01 / .01 | .00 / .00 / .00 |
| hand | 1 / 2 / 3 | .82 / .88 / .89 | .61 / .66 / .65 | .52-.53 | .49 / .43 / .34 | .33 / .53 / .51 | .43 / .43 / .52 |
| cell | 1 / 2 / 3 | .90 / .95 / .95 | .64 / .72 / .67 | .51-.54 | .43 / .50 / .40 | .36 / .34 / .40 | .30 / .30 / .35 |
| cell + probe | 1 / 2 / 3 | .82 / .90 / .84 | .57 / .65 / .61 | .50-.53 | .46 / .60 / .40 | .57 / .47 / .44 | .39 / .44 / .47 |

Falls at 1x-3x over all slopes (of 432): none 41, hand 29, cell 30, cell + probe 31. ½x: everything falls 22-34 of 144 (the adders' ½x
weakness, not effort). Prediction e (cell ≥ 80% of the hand law's gain): with the probe **yes** (+5°: .44-.57 vs .33-.53); without it ~75%.
Prediction b: +7° on selection worlds .29-.47 (hand), +8° not tested on the ramp; the hips already saturate a third of the time.

**Odd / honest.** The load does not need effort here: 8 kg makes the walker faster (more momentum) and its descents fall with or without
effort. Speed is still compressed on the flat (.5 asked .6). The ES landscape is bistable (stalled gait vs climbing), so 6 worlds a
generation is too noisy. Slopes are gravity tilts: the transition at the ramp foot is a sudden turn of gravity, not a kink in the floor.

**Toy.** `docs/biped/`: runs "ramp 5°, no effort" (stalls, 0.77 m in 14 s), "ramp 5°, effort" (4.87 m), "ramp 5° + 8 kg" (10.75 m),
"down 8°, no effort" (10.2 m in 12 s), "down 8°, effort" (8.0 m); cell s1 with the probe at 1x on adders s1 at 1x, world 953; the floor is
drawn bent at the ramp foot and the meter shows E. `ECAL=probe WALK_GAINS=biped/results/gains_walk_s3_r2.json python biped/export_js.py`.

**Next.** Effort into the decision volume's fatigue (effort counted by the two-way counter); the same effort layer for the critters /
vivarium ramps; the ½x falls (field adders, which walk at ½x); a crouched gait or stronger hips for steeper slopes.
