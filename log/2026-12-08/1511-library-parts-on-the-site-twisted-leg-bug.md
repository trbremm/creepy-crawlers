## 2026-12-08 15:11 — Library parts on the site: twisted-leg bug, antennae, arena from the whole shelf, multiplier bench (design)


The owner said yes (via the coordinator) to four ports of the day's library work onto the site. This entry is the design. **It was written after the code was built and checked, not before**: the predictions below are what I expected while building, set down before the arena runs and the in-toy antenna runs were read.

1. **All-library bug with twisted legs in the critters toy** (`walk/web/libbug.js`, `libbug_parts.json` from `library/export_libbug.py`). Bugs A, B, C are three of the arena's D-with-twist mixes: library clock, wave, seek, cord, library legs (`leg_s2`, `leg_s3`) and the twist join turned by an `angle_s*` cell. The JS must replay Python (`library/results/js_ref_lib_*.json`) to float rounding.
   Prediction: leg commands within 1e-4; same food in the closed loop; in the toy about 7–15 a minute (the library legs halved food in Python, LOG 12:41).
2. **Antennae**: a feeler pair (`world.sense` ported as `libFeel`), feeding the `antenna_v3_s*` cell between seek and cord; selectable on the library bug. The toy's fallen wood serves as the logs.
   Prediction: fewer stuck windows near wood, as in Python's log arena; food about the same.
3. **Arena from the whole shelf** (`docs/arena/arena.js`): genome slots clock, wave, sense (seek v3 s1–3 or three seer mixes), cord, legs (`old:2`, `old:3`, `leg_s2`, `leg_s3`), twist (none, `angle_s2`, `angle_s3`); bodies 3–8. The brain is `LIBBUG.Brain(spec)`, the same code as the toy.
   Prediction: old legs take over (library legs halve food); seek beats the seer at small sizes; mean food rises from about 5–6 to 7–9 by gen 40, mostly in the first 10 generations.
4. **Multiplier bench on the shelves page** (`docs/catalog/twist.js`, `twist_parts.js` from `library/export_twistdemo.py`): two `nangle` parts and two twist joins giving a·b·c live, with sliders.
   Prediction: arrows equal to Python within 1e-5; a·b·c within RMSE 0.03 of the exact product (LOG 14:39 gives 0.016–0.022).
