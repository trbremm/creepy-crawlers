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
