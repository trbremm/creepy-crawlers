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
