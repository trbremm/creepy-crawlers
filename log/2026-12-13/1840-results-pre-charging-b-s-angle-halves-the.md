## 2026-12-13 18:40 — Results: pre-charging b's angle halves the product's wait; only an exact hold keeps it

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L98 A product needs a twist or time. Arrow-port cells cannot (odd map, miss 1.00, 3 seeds). As phases, two opposite twists and a sum give a·b in 1 tick; as a count, K ticks (rms 0.020 at K=8). The lea
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Run: `python volumes/precharge.py --pairs 200 --json volumes/results/precharge.json` (output `volumes/results/precharge.txt`, 13 s). Board `volumes/products/precharged.json`. Predictions: [18:39](1839-prediction-a-pre-charged-multiplier-b-s-angle.md). "Ticks" = ticks after the step until rms stays under 0.05 (0 = the step's own tick).

| test | live (cell always on) | sample-and-hold (switch) | shelf hold part |
|---|---|---|---|
| a steps, b's angle already made | **2** (0.020) | **2** (0.020) | never (0.08 → 0.12) |
| b steps, a steady | 4 | 4 | never |
| cold start, both appear at once | 4 | 4 | never |
| b loaded 8 ticks, then unplugged; a steps | never (0.30: lost b) | **2, and holds** (0.0205 at tick 40) | never (0.38) |

Against the predictions:
- a-step 1-2 ticks: **held** (2). Pre-charging halves the wait (2 vs 4 for a cold start). The two left are the shelf adder's lag (tick 1 is 0.074), not the angle.
- b-step about 5 plus one for the store: **partly wrong**. 4 ticks, the same as cold, and the switch store adds nothing (it passes the live angle while loading). PR 348's "about 5" counted the first tick as 1: same number.
- Sample-and-hold keeps b for ever: **held** (0.0205 after 32 ticks unplugged, same as live). The live cell loses b the moment its input goes (0.30).
- Learned hold fades within 10-20 ticks: **wrong, worse**. hold_d97_field_s1 does not carry an angle arrow at all (0.075 even while loading, 0.38 unplugged). It was schooled as a mirror pair on the antenna's touch strength (a dip); its persist 0.8 at 17:21 was for that use. Not chased: an angle store would need its own school, and the exact switch already does the job.

What it says: the product's wait is two separate costs. Making b's angle (2 ticks with the learned cell) can be paid early and held, so a fast signal meeting a slow factor costs only the twist and the adder (2 ticks; 1 with exact plus). This is the radio's local oscillator: the phase is always ready. For emergent design: a slow factor (a want, a gain, a context) should be stored as an angle, and fast signals turned by it. Anything that sets a slow phase (a clock ring, a held contact on a ring) is a pre-charged multiplier.

Next: a clock ring's phase as b (no learned cell, no store); a want that sets a twist on a fast sensory stream in a live body.
