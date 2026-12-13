## 2026-12-13 03:01 — Leg that holds off 1x: results of mixed-density DAgger


Results of the design in LOG 2026-12-13 (mixed-density DAgger). Body test: `library/bug_density.py SPECS=toy SWAP=legs LEGPART=<part> MODS=legs` (all legs one part; only legs off 1x), held-out worlds 400000–400009, 10 worlds per cell. Food ½x / 1x / 2x / 3x; in brackets the worlds with 0 food at ½x.

| legs | A | C | B |
|---|---|---|---|
| shelf (toy mix leg_s2/s3) | 0.5 / 14.2 / 5.3 / 5.3 | 0.3 / 12.3 / 5.1 / 4.7 | 0.2 / 9.5 / 3.3 / 1.5 |
| leg_field_best_s4 (PR 220) | 3.1 / 12.9 / 10.0 / 13.1 | 2.9 / 12.9 / 9.8 / 13.9 | 2.0 / 9.1 / 6.6 / 9.1 |
| mix_s1 (fresh) | 6.6 / 10.5 / 10.6 / 10.5 | 6.9 / 10.4 / 11.1 / 11.0 | |
| mix_s2 (fresh) | 7.5 / 12.4 / 9.4 / 10.1 | 6.7 / 12.8 / 9.4 / 10.4 | 4.0 / 8.2 / 6.3 / 4.9 |
| mix_s3 (fresh) | 1.4 / 5.4 / 4.6 / 6.1 | 1.3 / 4.4 / 4.5 / 5.5 | |
| mixinit_s1 (from best_s4) | 3.1 / 10.0 / 5.8 / 4.7 | 3.2 / 11.0 / 6.3 / 4.5 | |
| mixinit_s2 | 4.3 (6) / 6.7 / 7.2 / 8.8 | 4.1 (7) / 7.6 / 7.3 / 9.0 | |
| **mixinit_s3** | 3.5 (3) / **12.9 / 11.0 / 11.3** | 3.6 (4) / **11.9 / 11.3 / 11.6** | 2.4 (5) / **10.5 / 8.9 / 7.8** |

**Schools.** Every one of the six kept its round 0 (`LEG_BEST`): the on-policy rounds made the walk worse again, at mixed density as at 1x. So the "mixed-density rollouts" never entered a kept part; the gains come from the extra 3,000 (fresh) or 1,500 (warm) steps of mixed-density training on teacher data, and from seed luck. `leg_field_mixinit_s3` is the first field leg to pass the leg school's own bar (walk 16.1 of 19.8 m, turn 4.58 of 5.33 rad); its JSON was written `ready: true` by the school and is set back to not-ready here (the pool rule: ready only after another agent verifies).

**Against the bar** (½x, 2x, 3x ≥ 70% and 1x ≥ 85% of the shelf bug at 1x): mixinit_s3 passes 1x, 2x and 3x in all three bugs and fails ½x in all three (2.4–3.6 food against ≥ 6.7–9.9). No leg holds ½x yet. Fresh mix_s1/s2 are the best at ½x (6.6–7.5 in A, C) but still below the bar, and mix_s2 drops at 3x in B.

**Against the predictions.** Fresh arm "1 of 3 seeds reaches ½x ≥ 6": 2 of 3 did (mix_s1, s2). Compounding arm "½x 5–8 in 2 of 3, 2x–3x stay": wrong, ½x 3.1–4.3, and 2x–3x held only in s3. No arm met the full bar: right.

**Is the ½x failure a shared cloud?** The toy runs all legs of one part as one batched strip, so one unlucky ½x cloud stops every leg at once (3–7 of 10 worlds at 0 food). With one cloud per leg (`PERLEG=1`), mixinit_s3 ½x: A 2.6, C 2.7, B 2.2, with fewer dead worlds but no more food; 2x 9.4 / 9.6 / 7.2. So it is not one bad draw; the leg is imprecise at 8 points per ring. Alone, the school's straight-walk test of mixinit_s3 over 6 body seeds is 0.3–22.8 m at ½x and 1.8–20.4 m at 1x: the single-seed walk test the school selects on is very noisy.

**Next (running).** Compounding again from mixinit_s3 with ½x weighted (MS=0.5,0.5,0.5,0.75,1,2,3), 3 seeds.

### Compounding generations (added later the same night)

Each school starts from the previous best leg (`INIT=`), weights ½x in the density mix and keeps only teacher data (DAgger rounds were never kept).
- Gen 1 `FIELD=1 LEG_BEST=1 LEG_MIXROLL=1 ROUNDS=3 MS=0.5,0.5,0.5,0.75,1,2,3 TAG=_half INIT=leg_field_mixinit_s3 STEPS=1500 SEED=1..3`; every seed again kept round 0.
- Gen 2 `FIELD=1 ROUNDS=1 MS=0.5,0.5,0.5,0.5,1,2,3 TAG=_half2 INIT=leg_field_half_s1 STEPS=3000 SEED=1..3`.

Worlds 400000+ (now used to choose), food ½x / 1x / 2x / 3x (zero-food worlds at ½x):

| legs | A | C | B |
|---|---|---|---|
| half_s1 | 5.8 (2) / 13.8 / 13.5 / 12.1 | 6.6 (2) / 14.3 / 13.6 / 12.7 | 4.3 / 9.9 / 10.3 / 8.9 |
| half_s2 | 3.0 / 10.6 / 10.2 / 9.7 | 3.4 / 10.9 / 10.2 / 10.0 | |
| half_s3 | 4.3 / 10.2 / 8.8 / 8.4 | 4.7 / 10.6 / 9.5 / 9.5 | |
| half2_s1 | 2.1 / 0.6 / 3.7 / 3.0 (collapsed) | 2.5 / 0.9 / 4.4 / 3.1 | |
| half2_s2 | 6.3 / 12.5 / 11.5 / 11.9 | 6.7 / 12.5 / 12.4 / 12.8 | |
| half2_s3 | 6.2 / 12.8 / 13.5 / 13.0 | 6.7 / 13.4 / 13.4 / 13.4 | 4.0 / 9.4 / 10.6 / 9.4 |

**Confirmation on new worlds 500000–500009** (never used to choose; `OUT=_w5`):

| legs | A | C | B |
|---|---|---|---|
| shelf | 0.9 / 13.3 / 4.8 / 6.6 | 0.0 / 11.3 / 3.6 / 3.4 | 0.5 / 9.4 / 3.7 / 2.9 |
| half_s1 | 5.3 / 12.2 / 8.3 / 8.4 | 6.0 / 12.4 / 9.0 / 9.3 | 4.3 / 9.5 / 5.8 / 6.8 |
| **half2_s3** | 5.3 / 11.6 / 10.1 / 10.9 | 5.9 / 12.4 / 10.5 / 11.3 | 3.5 / 8.8 / 6.5 / 8.0 |

Against the bar (vs the shelf bug at exact 1x): half2_s3 1x 87% / 110% / 94% (pass); 2x 76% / 93% / 69% (B misses 70% by 0.1 food); 3x 82% / 100% / 85% (pass); ½x 40% / 52% / 37% (fail). The shelf legs keep 31–50% at 2x–3x and 0–7% at ½x.

**Reading.** Compounding works: each generation starts from the last leg and moves ½x up a little (shelf 0–0.9 → best_s4 2–3 → mixinit_s3 2.4–3.6 → half/half2 3.5–6.7) while 1x–3x come up to the shelf's 1x. Generation 2 shows diminishing returns at ½x and one seed collapsed (half2_s1, 1x 0.6). The leg holds 1x–3x; it does not hold ½x. Lineage of half2_s3: field leg school seed 4 (keep-best) → mixed-density warm start seed 3 → ½x-weighted seeds 1 → 3. One lineage: each generation's 3 seeds are training seeds of the same parent, so "3 seeds" here means 3 tries per generation, not 3 independent legs.

**Next.** ½x seems to need more than more training: 8 points per ring for a part with 2 slices. Candidates: the leg as 3–4 part slices (more points per leg at ½x), or H=1 (smoother field). Opened in debt.
