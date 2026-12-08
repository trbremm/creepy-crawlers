## 2026-12-08 13:33 — Seeing bug in the critters toy: library field port, eye ring and bearing ring ported to JS


**Ask (owner, 12:25, via the project chat):** add the seeing bug (LOG 2026-12-08 13:14, stage VC of `library/arena.py`) to the critters toy, as was done for the volume bug (LOG 09:08); draw its eye.

**Built on:** branch `claude/part-library` (merged into this branch; it carries the shelved vision parts and `library/vision.py`). The vision thread's PR 36 is not merged; nothing here needs its files, but this PR should be merged after it and after the library.

**Code:**
- `library/export_js.py` (new): writes `walk/web/seebug_parts.json` (24 KB: `wave_invert_s1-3`, `relay_s1-3`, `bearing_s1-3`, `steer_s1-3`, and three named bugs) and three tick-by-tick references `library/results/js_ref_seer_{A_ns4,B_ns8,C_ns6}.json` (world seed 100000). The toy's bugs are arena mixes that ate well: A = `arena_VC_ns4` mix 4 (15.0), B = `arena_VC_ns8` mix 2 (13.2), C = `arena_VC_ns8` mix 0 (10.9). Chains are cut into pieces of 4 slices, with parts used in turn, so any length works. The references reproduce the arena's world 0 for A (14) and B (5).
- `walk/web/seebug.js` (new): Strip (field port), Chain, Ring, ring eyes, Seer (bearing ring plus its mirror image, arrow, steer), Brain. Reuses `vbug.js` for the Ribbon, the old legs and the body.
- `walk/web/seebug_test.js` (new); `walk/web/page.html`: a "Seeing bug" type with an A/B/C picker, the live segment slider (3–16), the eye ring drawn round the head (12 dots, darker = brighter, plus the bearing ring's arrow), notes. It shares the volume bug's food patch and moving moths. `build.py` inlines it.

**Check against Python (`node walk/web/seebug_test.js`):**

| bug, segments, ticks | eye ring | leg commands, same inputs | steer / clock | closed loop: food (Python) | path diff |
|---|---|---|---|---|---|
| A, 4, 3000 | 1e-8 | 8.0e-4 | 3.4e-5 / 3.3e-4 | 14 (14) | up to 0.51 m (from tick 2428) |
| B, 8, 3000 | 3e-8 | 6.8e-5 | 6.0e-5 / 1.7e-6 | 5 (5) | 2.2e-4 m |
| C, 6, 1500 | 3e-8 | 1.2e-5 | 8.0e-6 / 7.8e-7 | 5 (5) | 1.3e-4 m |

The differences start at float32 rounding (A's clock: 6e-9 at tick 1, 1e-6 at 100, 3e-5 at 3000) and build up in the free-running clock ring and the bearing ring, which have no input to pull them back. So A's path drifts after 49 s but eats the same. Larger than the first volume bug (1e-5), but I read it as 32-bit drift, not a port error. I did not rerun Python in 64-bit to prove it.

**In the toy (headless Chromium, 2× speed, 4 runs, no page errors; one world each, qualitative):** A at 4 segments ate 60 in 130 s (about 28 a minute; the moving moths and the patch make the island richer than the arena). B at 8 segments ate 14 in 51 s, then the spider caught it. C at 6 ate 8 in 51 s, then the spider caught it. A at 8 segments ate 23 in 195 s, with two stuck spells against obstacles of 30–60 s. As for the volume bug, the spider and obstacles it cannot feel are what stop it.

**Next:** a 64-bit Python run to confirm the drift reading; the seeing bug with the antenna part once one is ready.
