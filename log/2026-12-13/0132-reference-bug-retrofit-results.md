## 2026-12-13 01:32 — Reference bug retrofit: results


Thread "Retrofit the critters bug as reference" (claude:h2egye). Design and predictions: LOG 2026-12-12 22:23. Split with the density Director
(their PR 204: cord frelay_L1H3 and twist angle_field baked at 1x are now the toy's default, "now"; the old bugs are `BUGS_BEFORE_1212`).

**Code**
- `library/refbug.py`: the toy bug whole (export_libbug BUGS_BEFORE_1212 A/B/C, 6 segments, bending arm leaky, two eyes, bug.py food arena 60 s),
  every strip at density m through `fieldpart.CloudStrip` (jitter 0.05), D=e exact 1x; one arm per swap; `KEEP=leg_` holds named parts exact.
- `library/refscan.py`: the scan board's two trained parts at density m, the rest of bug A exact, antscan.py wood world.
- Compiled boards (board gate passes): `volumes/boards/strip_libbug_{twist,bend,danger,scanhold,scanover}.json` -> `docs/critters/compiled/*.js`
  via `volumes/toys.json` (new `vary_id`: a strip part named per seed, `volumes/toys.py`). Toy: Build switch before / now / reference
  (`walk/web/libbug.js`, `page.html`; `libbug_parts.json` gains `bugs_before` and angle_s3, other parts byte-identical).
- Checks: `node walk/web/ref_board_test.js`: compiled bend = the page's copy to 9.2e-8; compiled twist = turn arithmetic exactly; the compiled
  angle_field sample's gain differs from the page's baked sample by 0.03-0.05 on average (two samples of one field part).

**1. Whole bug at density** (3 bugs; e: 10 worlds; ½x-2x: 3 cloud draws x 10 worlds; 3x: 2 x 8). Food per world, bug A (B, C alike; summary.txt):

| arm | exact 1x | ½x | 1x jittered | 2x | 3x |
| --- | --- | --- | --- | --- | --- |
| current | 11.7 | 0.2 | 0.9 | 0.3 | 0.0 |
| angle_field | 11.1 | 0.4 | 1.0 | 0.3 | 0.0 |
| clock field | 7.5 | 0.7 | 2.5 | 3.0 | 2.5 |
| wave field | 9.4 | 0.6 | 1.3 | 0.1 | 0.1 |

Every arm starves on any jittered cloud, even at 1x. Cord swaps (relay_avg, frelay) = current to the last food item at exact 1x: **while the bug
bends, the legs hear no steer, so the cord is unused** and the twist hears steer 0 (a fixed stroke gain). Prediction "½x improves but stays under
half of 1x" was too kind: no single swap helps at ½x.

**2. What kills it** (bug A, 1x jittered, 2 worlds, probe): legs exact -> 0 food; legs + clock/wave exact -> 13 (as exact 1x). Control, legs held
exact, rest at density (2 draws x 8 worlds per cell):

| bug | arm | ½x | 1x | 2x | 3x |
| --- | --- | --- | --- | --- | --- |
| A | current | 2.1 | 2.2 | 0.2 | 0.3 |
| A | field clock + wave | 5.4 | 5.8 | 6.4 | 6.2 |
| B | current | 1.9 | 2.6 | 0.1 | 0.2 |
| B | field clock + wave | 6.1 | 7.3 | 7.9 | 8.4 |
| C | current | 0.8 | 4.7 | 0.1 | 0.1 |
| C | field clock + wave | 5.9 | 7.1 | 6.0 | 6.9 |

(+ angle_field: 5.3-8.4, no clear change.) So two modules block the bug off exact 1x, the legs and the clock/wave; the field clock+wave fixes
the second and holds 55-75% of exact-1x food at every density. At exact 1x it costs (clock 7.5-9.0 vs 11-11.7): the Director's finding too.
**The leg is now the one blocker**: with a leg that held, this bug would run ½x-3x.

**3. Scan antennae inside bug A** (seed sets 1-3 x 8 fresh wood worlds, paired): field hold/override vs averaged: exact 1x +1.25 (95% -0.33..+2.83),
½x **+1.46 (+0.05..+2.87)**, 1x +0.33 (-1.24..+1.91), 2x -0.83 (-2.12..+0.46), 3x +0.79 (-0.76..+2.34); no antennae 4.12 food, stuck 0.49.
Meets the bar (ties 1x-3x, better ½x). Caveat: the seed-2 arm used override_field_s2, which is not ready; the toy uses override_field_s3 there.
Pool lead: debt/pool/2026-12-13-in-the-critters-library-bug-the-field-hold-and.md.

**4. The toy at 1x** (`sh walk/web/ref_toy_run.sh 9001 24 90 1`; 3 bugs x 24 fresh islands, 90 s, spider on, eye ring + danger eye, bending):
before 9.26 food, 35/72 died; now 10.86, 24 died; reference 9.79, 39 died. Paired food differences all include 0 (e.g. reference vs now:
A -0.50, B -0.54, C -2.17 (-5.47..+1.14)). Deaths: reference 39 vs now 24 of 72 (pits 7 vs 3, spider 26 vs 19): looks worse, not yet
separated (see below).

**Compared with the predictions**: compiled-module count right (5 of 9 modules compile incl. the scan; clock, wave, cord, legs, eye ring do not:
debt/tech/2026-12-12-reference-bug-modules-the-compiler-cannot-take.md). ½x not improved by anything available.

**Decision**: the retrofit is NOT accepted as the default build (no ½x gain; the reference build dies more in the toy). Default stays "now".
Accepted on the bench-in-body test: field scan parts (lead in the pool). Next for the reference bug: a leg that holds off 1x (the Director's leg
school; the control above is its acceptance test), and a clock part that keeps exact-1x food (or a field clock schooled for it).

**5. Which board cost lives** (same 72 islands, build `refnd` = reference with the danger join on the page's old adder): 10.54 food, 26 died
(pits 3), against now 10.86 / 24 and reference 9.79 / 39 (pits 7). So the compiled **danger join with the field adder fsum_L1H3 costs lives**
(a failed swap: the field adder ate fine in the fly but here steers the bug into pits and spiders more). Taken out of the toy (descriptor kept,
`volumes/boards/strip_libbug_danger.json`, with the reason). The reference build is now: now + compiled twist joins and bend cells (+ with
Scan on, compiled field hold/override); it ties now at 1x. Default build stays "now".
Results: walk/web/results/ref_toy/*.json, summary_s1.txt; library/results/refbug/*.json, summary.txt.
