## 2026-12-13 02:12 — Leg that holds off 1x: mixed-density DAgger, design and predictions


Owner (12-13 01:10, in the reference-bug thread): "Wait for a leg that holds". The reference bug (PR 231) is paused until a leg part holds off exact 1x.

**Diagnosis behind the recipe.** The field leg school already trains the part at 0.5–3x (FIELD=1), but its DAgger data come only from rollouts of the frozen leg at 1x: the states it learns to recover from are 1x states. At ½x the body drifts into states the school never saw.

**Recipe** (`library/school.py`, new `LEG_MIXROLL=1`): each DAgger rollout drives the body with the frozen field leg at a density drawn from 0.5, 0.75, 1, 2, 3 (fresh cloud); `LEG_BEST` keeps the round with the best mean straight walk over ½x, 1x, 2x. Two arms, 3 seeds each:
- fresh: `FIELD=1 LEG_BEST=1 LEG_MIXROLL=1 ROUNDS=4 TAG=_mix JOB=leg SEED=1..3 STEPS=3000`;
- compounding: the same from `INIT=leg_field_best_s4` (the leg that holds 2x–3x), STEPS=1500, TAG=_mixinit, SEED=1..3.

**Bar for "a leg that holds"** (set before results): in the legs-turn bug (`library/bug_density.py SPECS=toy SWAP=legs MODS=legs`, held-out worlds 400000+, 10 worlds, bugs A, C, B), food at ½x, 2x, 3x each ≥ 70% of the shelf bug's exact 1x (14.2 / 12.3 / 9.5), and at 1x ≥ 85% of it. Then a pool lead; ready only after another agent verifies.

**Predictions.** Fresh arm: 1 of 3 seeds reaches ½x ≥ 6 food (half the bar). Compounding arm: ½x rises to 5–8 food in 2 of 3 seeds and 2x–3x stay. No arm meets the full bar at ½x on the first try. What would change my mind: if ½x stays at 2–3 food in all six, the ½x failure is not about unseen states, and the next suspect is the leg's own field form (H=3 harmonics, 1 sheet) at 8 points per ring.
