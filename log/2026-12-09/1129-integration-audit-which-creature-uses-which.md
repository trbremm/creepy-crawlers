## 2026-12-09 11:29 — Integration audit: which creature uses which shelf part; water field-chain swap design


Thread "Integrate new parts across shelf and toys" (owner 12-09: "are we integrating well new developments?"). Today's parts mostly
landed only in the toy of the thread that made them. Audit at main c904bd5 (PR 81):

| Creature / toy | Uses now | Best on the shelf | Gap |
|---|---|---|---|
| Critters library bug | cords relay_s1-3 (summed, pre-12-08), wave_invert, seek_v3, angle, leg_s2/s3; antennae + scan; FOLLOW bend; danger eye; memory map | relay_avg / frelay_L1H3 | cords are pre-averaging parts |
| Arena + vivarium (`docs/arena/parts.js`) | copy of the critters page | – | stale since 12-08 (no FOLLOW, scan, memory). Regenerated with `python docs/arena/build.py`: arena `run_node.js 1 2` gives byte-identical output with old and new file |
| Terrain | sum_avg adders at 1x | fsum_L1H3 | none at 1x |
| Water (fish, octopus, crab) | wave_body_avg_s2, relay_avg_s3, fin_es | wave_body_field_s1-3, frelay_L1H3 | ½x loses 1/3-1/2 of the food |
| Fruit fly | sum_avg + normalizer (toy default) | fsum_L1H3 | field adders and normalizer never run together |
| Grasshopper | unprobed eye, relay_avg_s3 delay line, sum_avg | normalizer/probe, field relay/adder | ½x fails, 2-3x reads 1 m off |
| Biped | sum_avg adders, relay_avg_s3 leg clock | fsum_L1H3, frelay | ½x walks 17% |
| Spider | eye, steer, keep_c13_avg_s3 | normalizer/probe eye | untested |
| Bend, antennae, tentacle | current | – | none |

## Water swap: design and predictions

Swap the fish's (and octopus's) wave chain `wave_body_avg_s2` -> `wave_body_field_s{1,2,3}` and cord `relay_avg_s3` -> field relay
(`frelay_L1H3_s{1,3,4}`, the 3 of 4 seeds that held ½x), run as `fieldpart.CloudStrip` at density m. Clock ring, eye/steer and fin cells
unchanged (fin cells still at density m through DenseStrip). Food per minute with `water/density_day.py`, fin_es_s1, 3 mixes x 4 worlds
per density ½x, 1x, 2x, 3x.

Predictions: ½x rises from ~16 to >= 22 food/min (the field wave held 94-100% at ½x vs 50-56%); 1x-3x within 1.5 of the shelf
(25-27); relay field is worse at 1x in some seeds (83% vs 92%), so the cord swap alone may cost a little at 1x.
Bar to switch the toy: no worse than the shelf at 1x (within the world-to-world spread), better at ½x.

## Water swap: results (against the predictions)

Code: `water/finschool.py` `strip()` runs field parts as `fieldpart.CloudStrip`, `get()` loads field parts (and `name@1x` = a field part
baked once at 1x, `fieldpart.bake`, for the browser); `water/fish.py` `WAVE` / `CORD` env (one name or a list per mix), `FINM` (fins at
their own density, diagnostic); `water/density_day.py` `WORLD0`.

**Round 1** (worlds 2000-2003, fin_es_s1, 3 mixes x 4 worlds = 12 per cell; `results/density_fish_int_*.json`):

| fish, food/min | ½x | 1x | 2x | 3x |
|---|---|---|---|---|
| shelf wave + shelf cord | 22.6 | 26.9 | 24.8 | 25.7 |
| field wave + shelf cord | 26.1 | 28.6 | 27.3 | 26.5 |
| field wave + field cord (frelay s1/s3/s4) | 21.2 | 27.6 | 24.6 | 26.3 |

Field relay costs at ½x: dropped. Field wave looked like a win everywhere, so it went to fresh worlds.

**Round 2, fresh worlds** (5000-5003, fins fin_es_s1-3 x 3 mixes x 4 worlds = 36 per cell; octopus fin_es_s1, 12 per cell;
`results/density_{fish,octopus}_int_{shelf,fwave}_fresh.json`):

| food/min | ½x | 1x | 2x | 3x |
|---|---|---|---|---|
| fish, shelf wave | 20.7 | **30.9** | 26.6 | 26.2 |
| fish, field wave | 18.9 | 28.8 | 26.3 | 26.9 |
| octopus, shelf wave | 9.1 (2 near-zero) | 11.0 | 9.8 | 10.3 |
| octopus, field wave | 9.8 | 10.2 | 10.3 | 10.8 |

**The field wave chain does not help the creatures** (fish ½x 18.9 vs 20.7, 1x 28.8 vs 30.9; octopus within 1). Round 1's win was fin seed 1
only (fresh worlds: fin s1 ½x 25.7 vs 19.7, but fin s2 16.6 vs 21.7, fin s3 14.5 vs 20.8). Prediction (½x >= 22) wrong.

**Why: the fins, not the chain** (diagnostic, `FINM=1`: chains at ½x, fin cells at 1x; worlds 5000-5003, 36 per cell):
shelf wave 26.1 / 26.5 / 24.3 (fins s1/s2/s3), field wave 25.6 / 25.8 / 25.0. With fins kept at 1x either chain loses only ~5 of 31 at ½x;
with fins at ½x the fish loses ~10. The fin cell is an old 16-point part thinned at ½x (deleted neurons, the PR 81 cause 2), and an
8-joint chain is short enough that the shelf wave survives ½x in the pond.

**Decision:** creatures keep `wave_body_avg_s2` + `relay_avg_s3`. The water toy gets a "Body wave" switch (shelf default, field part as
an option, baked at 1x). Next for water: a **field fin cell** (finschool on `FieldPart`), the part that actually limits ½x.

## Biped with field adders (SUMPART=fsum_L1H3_s{seed})

Code: `biped/board.py` `make_adders` reads `SUMPART` (default `sum_avg_s{seed}`; field parts run as `CloudStrip` inside the batched
`PartAdders`); `biped/brain.py` `DelayClock` reads `RELAYPART`; `biped/evaluate.py` `W0` (first world). Defaults unchanged.
Runs: `JOB=walk SWITCH=clock CLOCK=delay GAINS=biped/results/gains_walk_s3_r2.json ADDERS=part SEEDS=1,2,3 MS=0.5,1,2,3`, 7 tests per world.
Set A worlds 900-901 (`eval_walk_int_fsum.json`, against PR 80's `eval_walk_legs.json`, 42 per cell); set B fresh worlds 930-932, both arms
(`eval_walk_int_{shelf,fsum}_fresh.json`, 63 per cell).

| up at the end | ½x | 1x | 2x | 3x |
|---|---|---|---|---|
| shelf sum_avg, set A (PR 80, before even rings) | .19 | .98 | .95 | .98 |
| shelf sum_avg, set B (even rings, PR 81) | .71 | 1.00 | .97 | .97 |
| **field fsum_L1H3**, set A | **1.00** | .95 | .90 | .95 |
| **field fsum_L1H3**, set B | **.95** | .95 | .98 | .95 |
| mark miss, median: shelf set B | 1.46 m | **.08** | .38 | .37 |
| mark miss, median: field set B | .57 | .42 | **.14** | **.10** |

Speed at commands 0 / .4 / .8 m/s, 1x, set B: shelf .03 / .30 / .45, field -.06 / .41 / .46.

Reading: the field adders make the biped walk at ½x (95-100% up, from 19% / 71%) and hit the mark better at 2x-3x, but at 1x they fall
a little more (5 of 105 vs 1 of 105) and miss the mark more (.42 vs .08 m in set B). The gains were schooled around exact sums and tuned
on the shelf adder at 1x. Not "no worse at 1x", so the default stays `sum_avg`; handed to the biped thread (a gain school with field adders
in the loop is the obvious next step there).

## Fruit fly: field adders + normalizer together

Run: `NORM=1 NORM_PART='norm_e05_avg_s{seed}' ADDERS=part WORLDS=10`, field arm `SUMPART='fsum_L1H3_s{seed}' SEEDS=k MS=0.5,1,2,3`
(`fly/results/fly_eval_int_fsum_norm_s{1,2,3}.json`); shelf-adder arm at ½x `fly_eval_int_sum_norm_half.json`; shelf-adder arm at 1x-3x from
PR 74's `fly_eval_norme05_s*.json` (same worlds 500-509, same code path). Fruit per 20 s (crashes in 10 worlds), seeds 1 / 2 / 3:

| | ½x | 1x | 2x | 3x |
|---|---|---|---|---|
| shelf adder sum_avg | 18.6 / 14.2 / 8.7 (0/0/6) | 24.8 / 28.3 / 27.3 (0/6/0) | 25.7 / 26.8 / 26.0 (0) | 25.4 / 26.0 / 25.8 (0) |
| **field adder fsum_L1H3** | 19.3 / 14.6 / 15.9 (3/0/1) | 26.4 / 27.8 / 26.1 (1/4/0) | 25.8 / 27.2 / 25.6 (1/0/0) | 26.0 / 27.5 / 25.3 (1/0/0) |
| mean | 13.8 vs **16.6** | 26.8 vs 26.8 | 26.2 vs 26.2 | 25.7 vs 26.3 |

No worse at 1x-3x (means equal; crashes 7 vs 6 over 90 worlds), better at ½x (seed 3 no longer crashes into 8.7). At ½x the eye is the limit
now (field adders with a perfect eye eat 21.5-24.0, PR 81). **Adopted in the fly toy** (default "trained, field part"; the brake keeps the
16-point adder): `python fly/export_field.py` -> `docs/fly/fly_field.js`; JS vs Python on 60 ticks of held arrows, 3 seeds x 1x/2x:
max difference 1.2e-5 to 2.1e-5 (`node fly/field_check.js`). Python's default SUMPART is unchanged (other threads' scripts read it).

## Not swapped, and why
- Critters library bug cords (relay_s1-3, summed): the averaged relay ate the same in the bug (15.35 both, LOG 12-08), toy runs at 1x.
- Grasshopper and spider eyes: a normalizer or probe changes the arrow length their trained downstream cells (range cell, steer, KEEP)
  were schooled on; that needs a re-school, not a swap.
- Arena/vivarium: the stale copy is rebuilt (twice: also after PR 83/85, when walk/web/index.html was behind docs/critters).

Next: field fin cell (water ½x), field versions of the eye (fly ½x limit); re-check this table after each merge.
