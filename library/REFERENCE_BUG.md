# The reference bug, and how to retrofit a creature

Owner, 2026-12-12 21:19: retrofit ONE bug first, the critters library bug, as the project's **reference creature**: the place where
every part we learn has to prove itself in a living body, not only on its bench. Other creatures follow one at a time, only after the
reference bug wins or ties, and only with the owner's go.

## What the reference bug is (2026-12-12)

The toy's library bug (`walk/web/libbug.js`, Python `library/compose.py` + `library/bendsteer.py`), with a **Build** switch in the
critters toy's Parts row:

| Build | What runs |
| --- | --- |
| before | the parts before 12-12: cord relay_s1-3 and twist angle_s2/s3 (summed 16-point parts), page copies |
| now | the density Director's swap (PR 204): cord frelay_L1H3 and twist angle_field, baked at 1x, page copies |
| reference | now, plus the twist joins, bend cells and (with Scan on) the field scan hold and override as **compiled boards** (`volumes/boards/strip_libbug_*.json` -> `docs/critters/compiled/*.js`) |

Modules and what each is for (default: bending, eye ring with danger eye, antennae off):

| Module | Part | Volume? | Compiled? | Density |
| --- | --- | --- | --- | --- |
| clock ring (rhythm) | wave_invert_s2/s3, 7 slices closed | volume | no: loops refused | fails off exact 1x (chatters at 2x-3x) |
| wave chain (gait phase down the body) | wave_invert_s2/s3 pieces | volume | no: multi-slice pieces | fails off exact 1x |
| eye ring + steer (where food is) | bearing_s3 + steer_s1 (old Ribbon kernel) | volume | no kernel | not on the density path |
| danger join (steer away from water, pits) | the fly's arrow adder (page copy) | volume | compiled with fsum_L1H3, but that cost lives in the toy: not used | field adder holds on its bench |
| cord (steer down the body) | relay / frelay | volume | no: multi-slice pieces | **unused while bending**: legs hear no steer |
| legs (stride) | leg_s2/s3 | volume | no: summed links, gate refuses | fails off exact 1x; field leg 0/4 |
| twist join (stroke gain from steer) | angle / angle_field + turn | volume + geometry | **yes** | field holds; while bending it hears steer 0 |
| bend cells (follow the leader) | follow_chain_avg_s3 | volume | **yes** (= page copy to 9e-8) | holds |
| scan hold / override (antennae) | hold_d97, override; reference: field | volume | **yes** | field holds; commit is still a hand rule |

So: 9 modules, all trained volumes (the scan's commit, the odometer, servo and joins are hand glue). 4 run compiled in the reference build
(twist, bend, scan hold, scan override); the danger join compiles but lost.

## Where it stands (2026-12-13, log 01:32)

- Off exact 1x the whole bug starves on any jittered cloud, even 1x jittered. Two modules do it: the legs and the clock/wave. With the legs held
  exact, the field clock + wave keep 5-8 food (55-75% of exact 1x) at ½x, 1x, 2x and 3x. **A leg that holds off 1x is the one thing missing.**
- Field scan parts: tie 1x-3x, win ½x inside the bug (pool lead). Danger join with the field adder: more deaths. Cord: unused while bending.
- Toy at 1x, 72 islands: reference (twist + bend compiled) ties now.
- Default build stays "now" until the bug improves at ½x.

## The recipe (for spider, grasshopper, water creatures: one at a time, with the owner)

1. **Map the creature's modules** as above: part, what it is for, density verdict, whether the compiler takes it. Find dead modules
   (here: the cord while bending) before testing swaps in them.
2. **Whole-body test at density**: `library/refbug.py` pattern. Route every strip of the brain to `fieldpart.CloudStrip` at m = ½, 1, 2, 3
   (jitter 0.05) plus the exact 1x; 3 bugs or mixes, 2-3 cloud draws, 8-10 fresh worlds; one arm per swap.
3. **Find the killers with KEEP**: hold strips of named parts at exact 1x (`KEEP=leg_,wave_`) while the rest runs at density. A swap can
   only show in the body once the killers are held or fixed.
4. **Test each swap alone inside the body** (`library/refscan.py` pattern: only that module at density, the rest exact), paired worlds,
   95% interval of the paired difference. Accept if it wins or ties at 1x-3x and improves ½x; use only ready parts (a seed that misses its
   bar is replaced by another seed).
5. **Compile what the compiler takes** (`volumes/boards/strip_<creature>_*.json`, the board gate must pass), add it to `volumes/toys.json`
   (`vary_id` names the shelf part per seed), build with `python -m volumes.toys build --no-refresh --only <key>`, and check it against the
   toy's own copy (`walk/web/ref_board_test.js`).
6. **Toy at 1x**: the Build switch, the same fresh islands for every build (`walk/web/ref_toy_run.sh`, `ref_toy_summary.py`).
7. Log, pool lead for each swap that wins, site (toy page + journal), and the debt item for what the compiler cannot take.

Results: log 2026-12-12 "Reference bug retrofit" entries; numbers in `library/results/refbug/summary.txt` and `walk/web/results/ref_toy/`.
