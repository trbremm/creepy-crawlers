## 2026-12-09 07:53 — Critters toy: eye ring + danger eye on the library bug (design, predictions)

Owner asked (thread "Update the main critter toy with new skills") whether the critters toy has all the relevant new skills.

**Audit** (critters toy `docs/critters/` = `walk/web/page.html` built by `walk/web/build.py`; built page identical to the committed one):
- In: library bug with scanning antennae (PR 61) and Turn bend/legs + Walk forward/back (PR 62); seeing bug; volume bug.
- Missing and fits the island: the terrain page's danger eye (PR 57; island has ponds, a shore and deadly ant-lion pits, nothing sees them); the eye ring only on the separate seeing bug, which still turns with its legs.
- Not crawler skills on this island, left in their own toys: drum skin and tip grip (tentacle), range cell (grasshopper), KEEP school (spider), fruit fly.
- Drawing: the page has its own older copy of the pyrography drawing code, not `docs/style/pyro.js`.

**Design (no new training):**
- `walk/web/libbug.js`: `DangerSeer` = terrain `addShore` (second copy of the seer's bearing ring on danger points, half-turn seam, shelf arrow adder `sum_avg_s1..3` from `docs/terrain/adders.js`, steer part); `Brain.setDanger(seed, gain)`; `dangerEyes` = terrain `ringEyesR`.
- `page.html`: library bug gets an **Eyes** row: two (seek cell, as before) / ring (bearing_s3 + steer_s1, the arena's best seer) / ring+danger (adder seed 1, gain 1.5, range 4 m). Danger points every 0.5 m along the rims of ponds, shore posts and ant-lion pits within 4 m of the leading end. Works with bend/legs turning, head/tail first and the antennae.
- Parity: `node walk/web/danger_test.js` runs the page's DangerSeer against terrain.js addShore on the same random inputs (600 ticks x 3 adder seeds): identical leg commands (difference 0).

**Test** (`walk/web/danger_toy_eval.js ARM W0 NW SECS`, Playwright on the built page, seeded Math.random so all arms get the same 24 island worlds, whole arena running, 120 s per world, stops at the watched library bug's death): food, ticks in contact with water (head inside pond radius + 0.3 m or within 0.3 m of the shore), ticks near danger, deaths by cause. Arms: two, ring, d1, d2, d3.

**Predictions:**
1. Water contact: ring+danger (d1-d3) cuts contact ticks by at least half against ring alone.
2. Pit deaths: fewer with the danger eye, but counts will be small (a few per 24 worlds), so no firm claim.
3. Food: ring+danger at 90% or more of ring alone (terrain: 93-99%).
4. Eye ring vs two eyes: unknown here; in the arena the seer bugs were about as good as seek bugs (15.0 vs 14.4 food in their stages).

---

### Results (07:10–07:20 UTC runs; added to this entry)

Runs: `node walk/web/danger_toy_eval.js ARM 1 24 120` (spider on, worlds 1–24) and `node walk/web/danger_toy_eval.js ARM 25 24 120 0` (spider off, worlds 25–48), ARM = two, ring, d1, d2, d3; one process per arm in parallel. Raw: `walk/web/results/danger_toy/{spider,nospider}/*.json`; totals: `python walk/web/danger_toy_summary.py <dir>` → `results/danger_toy/summary_*.txt`.

**Harness fixes on the way (said plainly):** the first spider-on batch reused whatever body the previous world ended with (after the watched bug died the page switches to another kind), so 19–23 of 24 worlds errored; fixed by rebuilding the library bug and its brain before every world. The first "contact with water" measure (head within 0.3 m) was always 0 because collisions keep the head out; widened to 0.8 m. Only the fixed runs are reported.

| arm | pit deaths (spider on + off, of 48) | food per min (on / off) | food in all (on + off) | minutes alive (on + off) | ticks pressed on water |
|---|---|---|---|---|---|
| two eyes | 10 (6 + 4) | 11.2 / 6.9 | 586 | 67.7 | 26 |
| eye ring | 14 (6 + 8) | 10.3 / 9.2 | 627 | 64.5 | 420 |
| ring + danger, adder 1 (page default) | **2** (0 + 2) | 8.7 / 9.9 | **772** | 82.6 | 51 |
| ring + danger, adder 2 | 4 (2 + 2) | 10.8 / 8.4 | 752 | 80.2 | 30 |
| ring + danger, adder 3 | 2 (1 + 1) | 7.2 / 8.4 | 626 | 79.0 | 79 |

Spider deaths (spider on): 7, 7, 11, 9, 10 for the five arms; hunger and cold the rest.

**Against the predictions:**
1. ~ Water: contact is rare in every arm (0.0–0.3% of ticks), so there is little to cut; ring alone 420 ticks, danger eye 30–79 (–80% to –93%), but it rests on a few worlds. On this island water only blocks (bodies bump off ponds and the shore); it never drowns.
2. ✓ Pits: 2–4 deaths of 48 with the danger eye against 14 with the plain ring and 10 with two eyes. Small counts, but all three adder seeds agree.
3. ~ Food rate: adder 1 at 84% (spider on) and 108% (spider off) of the ring; adders 2 and 3 at 70–104%. Mixed, noisy (deaths cut runs short); total food is higher with adders 1 and 2 because the bugs live longer.
4. Eye ring vs two eyes: about the same total food (627 vs 586), faster without the spider (9.2 vs 6.9/min), slower with it (10.3 vs 11.2).

**Toy:** the library bug's Eyes row (two / ring / ring+danger, default ring+danger with adder 1); the eye ring is drawn at the leading end with the kit (ash marks = what the danger eye sees; arrows: rust food, ash away, ink sum). Drawing moved onto `docs/style/pyro.js` where it is shared: wood board under the world (`K.ground`), the kit's ink as the main burn, washes and the rhythm-phase leg colours from the kit's tints (no more hue wheel), body cores in `Pyro.PALE`, the own vignette dropped (the board darkens at its edges). Not moved: the body renderer (inkBody, limbs, shadows), which draws in metres with zoom-dependent detail; the kit draws in pixels at one scale, so moving it would be a rewrite with no gain in look.
Checks still pass: libbug_test.js, scan_test.js, bend_test.js; danger_test.js new (0 difference to terrain.js).
Not done: the arena page's `docs/arena/parts.js` (generated from the critters page) was not regenerated; the arena does not use the danger eye.

**Next:** a spider sense (the danger eye on the spider, as on the terrain page, but for a moving thing) since the spider is now the main killer of the library bug; the seeing bug type is now a subset of the library bug with the ring and could be retired.
