## 2026-12-13 10:49 — The two-want fish lowered from its plan matches the hand fish

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L42 A hand scaffold in the body's Python (the fish's demodulator) lowers to declared exact board ops (`times`, `over`, delays) and replays < 1e-12. **Do:** put scaffolds in the board via `volumes/lowe
  reflex L03 (you changed volumes/boards/strip/fish_wave12.d1.replay.json) Shelf parts fail far below their schooled input range: the adders ran cold (inputs 5-25x too small), so their floor error dominated. **Do:** read the schooled range off the datashe
  reflex L08 (you changed volumes/assemblies/fish_wave12.json) One shelf part per board join adds a tick of lag; a chain at 1 tick per join was too slow for a steering loop. **Do:** count the loop's lag budget and run fast chains in sub-ticks.
  reflex L13 (you changed added line matches ~latch|pulse|window) Small leaky cells make one smooth monotone kink; window, latch-with-reset and pulse-stretcher cells failed (0/9, 0/3, 0/12). **Do:** split a two-kink job into one-kink parts (two c
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


**What.** `volumes/lower.py lower_twowant(sheet, plan)` turns the IR thread's capability plan into a wiring file. The fixtures are volumes/ladder/twowant.*.json, from PR 286 and fixed in PR 288. Each module is a scope of the sheet: fish, fish/body, fish/cord, fish/cord/decode (used 12 times), fish/joint (used 12 times). Each node name carries `<want>__<plan op>`, so `rederive(board)` can read the plan back.
- Parts: clock = ring7_wave_invert_s3 (new assembly); wave = fish_wave12 (new assembly of wave_body_avg_s2); cord = wrelay_cord12_s2.
- Hand rules, all declared ops: send = delay + product + add + gain; decode = delay + product + mean + divide; bend = product + gain + add.
- Refusals: an unknown `does`, a missing parameter (tested), or a part the strip kernel can't take all raise `Gap` or land in the gaps list, never a default.
- Gaps (`volumes/held/fish_twowant.gaps.json`): /fish/head/locate (kernel: bearing_s2 is a mirror-paired ring), /fish/head/turn (kernel: steer_s2 has 2 slices), /fish/head/vigour (op: max over the eye ring). Steer s and vigour v enter as board inputs. kick/closed start the clock as compose.Ring does; this is a declared host scaffold.

**Numbers.**
- Against water/twowant.py `TwoWantFish('shared_wave', 2, 1x)`, built in float32 as exported and then run in float64, with the seer bypassed and steer and vigour both switching over 300 ticks: max |bend difference| over 12 joints is **1.2e-15** (test_lower).
- Board: 1,935 operations. verify 1.1e-16; native 3.3e-16 with reset. Round trip: the re-derived plan equals the plan on all 6 lowered lines.

**What the lowering caught.** The hand-written plan (made by reading the code) was wrong in 2 of 9 lines:
- the clock part: brain 2 runs wave_invert_s3, not s2. With s2 the bends drift by up to 0.41 within 300 ticks.
- decode was missing its quarter-turn delay on the vigour reference. The round trip found that before parity did.
- The ring size was prose ("a ring of 7") and is now a parameter.

All three are fixed in PR 288 (IR thread). Only a tick-by-tick parity against the running reference found the wrong part. This matches the hive lesson that the description-to-sheet step is the unreliable one (agent_shelf/DESIGN.md).

**Held.** In volumes/held/, because wrelay_avg_s2 is not ready and wave_invert_s3 has summed links.

**Not done.** The head scope; the clashes run as replays on the built board (the hive lesson "rerun every line's cases on change", which the IR thread handed to me); a live fish driven by the compiled board.
