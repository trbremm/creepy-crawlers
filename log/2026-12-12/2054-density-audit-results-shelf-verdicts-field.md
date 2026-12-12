## 2026-12-12 20:54 — Density audit results: shelf verdicts, field parts hold half density


Results for the [prediction entry](2040-density-audit-prediction-for-shelf-rerun-and.md). Thread "Close the density testing gaps"; debt item `debt/research/2026-12-12-density-transfer-checks-slipped.md`.

## What ran
- `SEEDBASE=7100|7200|7300 OUT=avg_eval_1212_c<base> python library/avg_eval.py <parts>`: every part `avg_eval` knows (81 shelf parts + 19 field parts), three fresh cloud draws each, settings exact 1×, jittered 1×, ½×, 2×, 3×. `python library/density_sweep_summary.py` → `library/results/density_sweep_1212.json`.
- Field schools, the known fix: `FIELD=1 JOB=nangle|angle|wave_invert SEED=1..3 python library/school.py` (2.0–4.0 min each), and `FIELD=1 JOB=hold DECAY=0.97 LR=0.003 VTAG=_d97` / `FIELD=1 JOB=override` in `library/commit.py` (new `FIELD` switch; ~4 min each). Field parts tested with the same `avg_eval` settings on the same three fresh clouds; hold/override with `commit.py`'s own test (2 cloud draws per density, unseen in training).
- Code: `library/avg_eval.py` (fresh clouds, field parts), `library/commit.py` (`FIELD=1`), `library/density_status.py` (table, `--write`, `--site`, `--check`), `library/density_registry_source.py` → `library/density_registry.json` (one verdict per part group plus 23 outside parts), `volumes/shelves.py` (each entry carries its `density` block), `.github/workflows/density.yml`, docs lines in AGENTS.md, CLAUDE.md, DEVELOP_VOLUMES.md, PARTS.md.

## Numbers (min–max over 3 clouds; field parts 3 seeds each)
| part | ½× | 1× | 2× | 3× |
|---|---|---|---|---|
| relay_avg_s2/s3 (12 slices followed) | .58–.92 | 1.00 | 1.00 | 1.00 |
| frelay_L1H3_s1 / s3 (field) | .92–1.00 / 1.00 | 1.00 | 1.00 | 1.00 |
| wave_body_avg_s1–3 | .33–.92 | 1.00 | 1.00 | 1.00 |
| wave_body_field_s1–3 | .92–1.00 | 1.00 | 1.00 | 1.00 |
| nangle_avg3x_s2 (cos RMSE) | .26–.29 | .04 | .04–.05 | .04 |
| **nangle_field_s1–3** | **.05–.09** | .04–.06 | .04–.06 | .04–.06 |
| angle_avg* ready (gain RMSE) | .06–.41 | .06–.10 | .07–.11 | .06–.12 |
| **angle_field_s1–3** | **.08–.16** | .07–.10 | .08–.10 | .07–.10 |
| wave_invert_s2/s3 (summed, on the shelf) | 0–.42 | 1.00 | .58–.92 | .42–.58 |
| **wave_invert_field_s1–3** | **.67–1.00** (s2, s3 1.00) | 1.00 | 1.00 | 1.00 |
| hold_d97_avg_s2 (RMSE) | .27 | .087 | .087 | .088 |
| **hold_d97_field_s1–3** | **.089–.094** | .074–.098 | .075–.086 | .072–.083 |
| override_avg_s1–3 | .29 | .079 | .082 | .088 |
| **override_field_s1–3** | **.095–.102** | .084 (s2 .115) | .085–.097 | .086–.091 |
| seek_v3_s1–3 (summed, on the shelf) | .17–.54 | .08–.09 | .12–.16 | .12–.16 |
| seek_v3_field_s1–3 | .16–.26 | .15–.17 | .15–.20 | .16–.22 |
| leg_s3 (summed, walk ratio) | .01–.05 | 1.08 | .07–.55 | .17–.25 |

## Against the predictions
1. nangle and angle field parts, ½× within 1.5× of their own 1× in at least 2 of 3 seeds (worst cloud): angle 2 of 3 (s1 1.3×, s2 1.5×, s3 2.3×), **held**; nangle 1 of 3 (s1 1.5×, s2 1.8×, s3 1.75×), **missed** by the worst-cloud ratio, though every nangle field seed at ½× (.05–.09) is 3–5× better than the shelf part (.26–.29). 1× within 1.5× of the shelf: held for both (nangle .04–.06 vs .04; angle .07–.10 vs .06–.10).
2. Wave invert field ≥ .9 at ½× in 2 of 3 seeds: **held** (s2, s3 1.00 in all clouds; s1 .67–1.00). 24-slice chains are harder: .38–1.00 at ½×.
3. The ½× loss of averaged cells is lost neurons, not the port: supported. Every field version that was schooled holds ½×. Seek remains the exception: its field form is flat across density but imprecise everywhere (.15–.26 vs .10 bar).

## Audit (where the gap was)
- Most Codex parts from 12-10 to 12-12 did sweep density in their schools: tree router (exact at ½×–3×, 3 seeds × 3 sizes), pillbug ports (8/16/32/48 points, 3 seeds), BOLT light recognition and trust, BOLT motion field (flat 42–50/70 at every density but under its bar), vestibular and residual pilots (fail at every density), greater-than/equality (identical at every density: the paired read-out cancels the cloud). The results just never reached PARTS.md or the shelf metadata.
- Real gaps (verdict `gap`, new item `debt/research/2026-12-12-density-gaps-left-after-audit.md`): BOLT helical pickup, BOLT shared-light predictor, tentacle twist part, vision steer cell. The BOLT motor volume fails off 1× (34/54 at ½×, 38/54 at 2×, 53/54 at 1×), 3× never run.
- Not point clouds (`not-a-cloud`, reason recorded): local reflex (3-site graph), paired actuator calibration, capacitor and curve-fitter descriptors, BOLT scalar schools, tentacle touch/bend cells, self-touch predictor.
- Overall: 103 ready shelf parts and 23 outside entries; holds 40, holds 1×–3× 35, 1× only 9, misses own bar 4, gap 6, not a cloud 14, superseded 18 (by row).

## Odd or suspicious
- `wave_invert_avg_s3` (16-point, averaged) holds ½× in all 3 clouds (1.00). It is the only 16-point part that does; I did not look into why.
- `override_field_s2` misses its bar at exact 1× (.115) yet passes at ½× and 2×–3× (.091–.097). Exact 1× uses sigma 0, the others jitter; it may sit on an unlucky sample of the field.
- `nangle_field` seeds score .060–.070 on the school's own test draw but .04–.06 on fresh clouds; the school marked 0/3 ready.

## Not done
No field part was swapped into a creature (no board tests), so the shelf's live parts are unchanged. Seek and leg still have no recipe that holds ½×. Next: board tests for the field invert, hold and override (critters toy antenna board), then the remaining 16-point parts in `debt/research/2026-12-12-sixteen-point-parts-still-fail-at-half-density.md`.
