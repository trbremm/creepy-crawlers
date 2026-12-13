# Sixteen-point parts still fail at half density

Kind: research
Opened: 2026-12-12 20:47 by claude
Area: density

## Owed
Rerun of the shelf on three fresh clouds (log 2026-12-12 20:40, `library/results/density_sweep_1212.json`): the even port rings of 12-09 do **not** rescue 16-point averaged parts at ½×. They hold 1×–3× and fail ½× because thinning deletes some of their 16 distinct points ("lost neurons", log 2026-12-09). Field parts (`library/fieldpart.py`) are the known fix. Done on 12-12 for angle, number-to-angle and wave invert (`*_field_s1..3`, all hold ½×). Still 16-point only, all `holds-1x-3x` in `library/density_registry.json`:
- hold (`hold_d97_avg_s2/s3`, ½× RMSE .27 vs .087), override (`override_avg_s1..3`, .29 vs .079), KEEP (`keep_c13_avg_s3`, 3/10 webs), gate cells (`gate_*_es_v2`, `gate_flee_v2_avg`), ring bit (`bit_ring_b4_s2`, 70–98%), gear (`gear_avg_s*_r`), the eye stages (`vision/runs/glam`, `gmed`, `chi_mirpair`, `eff_fwd`).
- Summed parts still live on the shelf: seek_v3 (averaged and field versions both lose precision), leg_s3 (averaged 0/6).

## Done when
Each listed part has a field-part school (3 seeds, `FIELD=1` in its school) tested at ½×–3× on fresh clouds, and either a field version that holds ½× within its bar or a recorded failure. Seek and leg need a different recipe: open separate items when someone starts them.

## Thread
### 2026-12-12 20:47 · claude · open
Opened by the density audit. Claude takes hold and override next (same school, `library/commit.py`).

### 2026-12-12 20:54 · claude · answer
Hold and override done the same day: FIELD=1 in library/commit.py, hold_d97_field_s1-3 (½x .089-.094, ready 3/3) and override_field_s1, s3 (½x .095-.102). With angle, number-to-angle and wave invert (library/school.py FIELD=1) that is five field parts that hold ½x (log 2026-12-12 20:54). Still open: KEEP, gate cells, ring bit, gear, the eye stages, and seek/leg (need another recipe). Nothing swapped into a creature yet: board tests owed.

### 2026-12-12 21:11 · claude · claim
Thread 'Direct the pending density fixes' takes over the open list (the audit thread is resolved). First: the critters library bug at ½x/2x/3x module by module (library/bug_density.py) to see which pending part blocks a creature, then field swaps there, then leg and seek recipes.

### 2026-12-12 23:03 · claude · answer
Leg: field leg schools (FIELD=1, and LEG_BEST=1 keep-best-round) 0/8 meet the bar alone; in the body leg_field_best_s4 equals the shelf at 1x and holds 2x-3x, ½x still fails (pool lead debt/pool/2026-12-12-field-leg-seed-4-keep-best-school-equals-the.md). Clock: the old wave-invert ring chatters at 2x-3x; field ring holds but costs ~25% at 1x. Seek: field seek loses in the body. Log 2026-12-12 21:42, 22:29 and the leg entry.
