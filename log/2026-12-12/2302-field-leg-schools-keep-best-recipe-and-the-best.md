## 2026-12-12 23:02 — Field leg schools: keep-best recipe, and the best legs in the body


Follows LOG 2026-12-12 22:29 (first field leg school 0/4).

**School.** `FIELD=1 LEG_BEST=1 ROUNDS=4 TAG=_best JOB=leg SEED=1..4 STEPS=3000 python library/school.py` (new `LEG_BEST` in `library/school.py`: keep the DAgger round whose part walked furthest straight on the school's own walk test, seed-0 world, one jittered 1x cloud). ~14 min per seed. Kept rounds: s1 r0, s2 r1, s3 r3, s4 r0. Final scoring (fresh clouds) straight walk / teacher 19.8 m and turn at steer +0.5 / teacher 5.33 rad: s1 11.8 m / 3.21, s2 11.6 / 3.55, s3 9.3 / −0.30, s4 18.6 / 1.68. Ready 0/4 (bar: walk ≥ 80% and turn ≥ 70%): s4 walks 94% but turns 32%; s1, s2 turn 60–67% but walk 59–60%. The selection walk is noisy across clouds (s2: 16.8 m when kept, 11.6 m at scoring).

**In the body** (`library/bug_density.py SPECS=toy SWAP=legs LEGPART=<part>`: all legs one part, only the legs module off 1x, legs-turn bug, held-out worlds 400000–400009, 10 worlds per cell; food A / C / B):

| legs | 1x | ½x | 2x | 3x |
|---|---|---|---|---|
| shelf (toy mix leg_s2/s3) | 14.2 / 12.3 / 9.5 | 0.5 / 0.3 / 0.2 | 5.3 / 5.1 / 3.3 | 5.3 / 4.7 / 1.5 |
| leg_field_best_s4 | 12.9 / 12.9 / 9.1 | 3.1 / 2.9 / 2.0 | 10.0 / 9.8 / 6.6 | 13.1 / 13.9 / 9.1 |
| leg_field_best_s2 | 9.6 / 9.5 / 7.6 | 5.7 / 6.2 / 3.6 | 9.6 / 9.8 / 7.1 | 10.3 / 10.3 / 7.2 |

(Worlds 300000+, A / C only, gave the same picture: s4 1x 11.7 / 11.9 vs leg_s3 11.4 / 11.2; 2x 10.3 / 11.8 vs 4.8 / 5.0.)

**Reading.** Field leg s4 is about level with the shelf legs at 1x (−1.3 / +0.6 / −0.4) and recovers 2x–3x (60–100% of 1x where the shelf keeps 16–43%). ½x is better than the shelf but still fails (2–3 food). Seed 2 is the most even across densities but costs a quarter at 1x. This rests on 1 seed of 4 (s4), chosen by the school's own walk test before any body run, and on the legs-turn bug only; in the toy's default (bending) the legs walk straight, so the turn shortfall that fails s4's bar may not matter there: that needs the bend board (thread "Retrofit the critters bug as reference" owns the whole-bug test). Submitted as a pool lead; not swapped into the toy.

**Next.** ½x for legs is still open: the school trains at 0.5–3x but the DAgger data come from 1x rollouts only; collecting DAgger rollouts at mixed density is the obvious next recipe. Then the clock's 1x loss.
