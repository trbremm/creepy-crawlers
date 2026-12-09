# Browser port of the crawler and chain simulations

- `sim.js`: JavaScript port of `walk/crawl.py` (Crawler), `walk/crawl_es.py` (LegRule, kinds `leg` and `leg3`) and `walk/chain.py` (Chain, SegRule). Same equations and constants.
- `ref.py` + `test.js`: the check. `ref.py` runs the Python originals with fixed starting states and writes `ref.json`; `node test.js` replays them in JS. On 7 cases the positions agree to about 1e-13, and to 7e-7 in one chaotic injured-body case.
- `index.html`: the "Pixel critters" playground (single file; `sim.js` and the trained rules are inlined). `page_template.html` is the same page with `/*SIM*/` and `/*RULES*/` placeholders.
- Trained rules used: `crawl_leg3_6_2_mb`, `crawl_leg_6_1_mix_g300`, `chain_seg_snake_12_2`, `chain_seg_worm_12_1`, `chain_seg_mix_12_2`.

Not ported: the sine/MLP baselines, `leg2`, the steering (target) runs.

## The volume bug (2026-12-08)

- `vbug.js`: JavaScript port of `bug/vol.py` (Ribbon), `bug/bug.py` (Clock, Brain), `bug/seek.py` (eyes) and the body of `walk/milli.py` (Millipede, no world). The link weights are rebuilt from each part's numbers as `vol.weights` does, so any number of segments works.
- `vbug_parts.json`: every trained part of the bug (wave + clock, port, cord, leg, seek v2; seeds 1–3), written by `bug/export_js.py`.
- `vbug_test.js`: `node vbug_test.js` replays `bug/results/js_ref_*.json` (written by `python bug/export_js.py`): brain alone, body alone, and the whole bug closed loop.
- `build.py` inlines both into the page at `/*VBUG*/`. The critter is the "Volume bug" type in the toy.

## The seeing bug (2026-12-08)

- `seebug.js`: JavaScript port of `library/port.py` (Strip, the field port), `library/compose.py` (Chain, Ring, Brain with a seer and the old legs) and `library/vision.py` (ring_eyes, Seer). Needs `vbug.js` (Ribbon, legs, body).
- `seebug_parts.json`: the library clock/wave invert and relay parts, the vision thread's bearing and steer parts (seeds 1–3), and the three seeing bugs A, B, C of the toy (arena mixes), written by `library/export_js.py`.
- `seebug_test.js`: `node seebug_test.js` replays `library/results/js_ref_seer_*.json`.
- `build.py` inlines both at `/*SEEBUG*/`. The critter is the "Seeing bug" type in the toy.

## The library bug (2026-12-08)

- `libbug.js`: the all-library bug of `library/compose.py` (Brain with the library legs, the twist join turned by an `angle` part, the optional `antenna` cell, the seer or seek, the old legs). Needs `seebug.js` and `vbug.js`. The arena (`docs/arena/`) builds its bugs with the same code.
- `libbug_parts.json`: bugs A, B, C (arena mixes with twisted legs), the antenna parts and the mixes the arena needs, written by `python library/export_libbug.py` (which also writes `library/results/js_ref_lib_*.json`).
- `libbug_test.js`: `node libbug_test.js` replays those references (7 runs; leg commands within 2e-4, same food in the closed loop; LOG 2026-12-08 15:11).
- `build.py` inlines both at `/*LIBBUG*/`. The critter is the "Library bug" type in the toy; its Antenna buttons add the feelers (`libFeel` in `page.html`, a port of `walk/world.py` sense).
- **Scanning antennae** (2026-12-09): `libbug.js` `ScanAntenna` (the board of `library/antscan.py`: trained hold and override as mirror pairs, hand commit); `page.html` sweeps the feelers with the bug's clock (`feelAngles`) and passes the two touch arrows. Parts come from `python library/export_libbug.py --scan` (also writes `library/results/js_ref_scan_s*.json`); `node scan_test.js` replays them (within 4e-6).
- **Eye ring and danger eye** (2026-12-09): `libbug.js` `DangerSeer` / `Brain.setDanger` / `dangerEyes`, the terrain page's danger eye (second bearing ring on danger points, half-turn seam, shelf arrow adder from `docs/terrain/adders.js`, inlined by `build.py` at `/*ADDERS*/`). The library bug's Eyes row: two (seek), ring (bearing_s3 + steer_s1), ring+danger (default; pond, shore and ant-lion pit rims within 4 m). `node danger_test.js` compares it with `docs/terrain/terrain.js` (0 difference). `danger_toy_eval.js` scores it in the page itself (Playwright on `docs/critters/index.html`; results in `results/danger_toy/`, LOG 2026-12-09 07:53).
- The page loads the shared drawing kit `../style/pyro.js` (board, ink, tints), so test the copy in `docs/critters/`, not `out/index.html`.
