## 2026-12-13 18:39 — Prediction: a pre-charged multiplier (b's angle held before a arrives)


Owner 18:37-18:38: "Can't we pre trigger the multiplier with a capacitor?", "Let's try, might be useful for emergent design". Follows PR 348 (log 18:02): the plane product is one twist, but making b's angle with the learned number-to-angle cell takes about 5 ticks.

Lookup: "hold capacitor precharge sample" found the exact capacitor bench (log 2026-12-11 00:28, hand scalar primitives) and the shelf hold part hold_d97_field_s1 (scan hold board, persist 0.8 at 17:21). L03 checked: arrows kept at length 0.4 for the adder. L98: the product is a twist.

Board `volumes/products/precharged.json`: strip_glue's chain (nangle_avg3x_s2 on b, twist the a arrow both ways, shelf adder fsum_L1H3_s1, halve), with the angle passing through a store before the twists:
- **live**: no store, the cell runs on b all the time (the cell's own settling is the charge);
- **sample-and-hold**: `switch(load, u, held one tick ago)`, exact geometry: b's angle is loaded while load = 1, then b's input may go to 0 and the angle stays;
- **learned hold**: shelf hold part on the angle arrow scaled to 0.4 (twists ignore length).

Tests (200 random pairs, a, b in [-0.95, 0.95]): (1) b steady from tick 0, a steps to a new value at tick 12: ticks until rms < 0.05; (2) a steady, b steps at tick 12; (3) load b for 8 ticks, then b's input goes to 0 and a steps at tick 12: does the product still use the old b, and for how long.

Predictions: (1) a-step answered in 1-2 ticks in all three (only the adder's one-tick lag), against about 5 for a cold start; (2) b-step still costs about 5 ticks, plus one for the store; (3) sample-and-hold keeps b exactly for ever (same error as live); learned hold fades (persist 0.8 at 17:21) and the product drifts within 10-20 ticks. What would change my mind: if (1) is not faster than a cold start, the latency is in the adder or the twist, not the angle, and pre-charging buys nothing.
