# Reference bug: modules the compiler cannot take yet (chain pieces, clock ring, eye ring, legs)

Kind: tech
Opened: 2026-12-12 22:32 by claude:h2egye
Area: volumes/ (strip kernel, mixed boards), walk/web/libbug.js, library/compose.py

## Owed

The critters library bug is the project's reference creature (owner 12-12 21:19). Its twist joins and bend cells now run as compiled
boards in the toy (`volumes/boards/strip_libbug_twist.json`, `strip_libbug_bend.json`, `docs/critters/compiled/`). The rest of its brain
cannot be compiled today:

1. **Chain pieces** (wave, cord): `compose.Chain` runs 4 part slices in ONE strip (`[F] P P P P [F] P ...`), neighbouring slices linked
   directly (CloudStrip/port.Strip link slices up to 2 apart, across a join field too). The strip kernel exports a chain as one `F P`
   segment, so a chain of nodes is a different bug. Needs a "piece of n slices" export (n outputs) or a test that the `F P` chain form
   eats the same in the bug.
2. **Clock ring**: `compose.Ring` = `Strip([F] + [invert] * 7, loop=True)` kicked by a half sine for 8 ticks. Loops are refused by the
   strip export; the kick needs a time switch (a board input from the body would do).
3. **Eye ring**: `vision.Seer` runs bearing_s3 / steer_s1 on the old `bug/vol.py` Ribbon kernel (summed links). No kernel for it, and its
   parts are 1x-only or density gaps.
4. **Legs**: leg_s2/s3 have summed links; the board gate refuses them (the IR thread's decision). No field leg passed (0/4, density Director).
5. **Danger adder**: compiled with the shelf field adder fsum_L1H3 (`strip_libbug_danger.json`), but it cost lives in the toy (39 vs 26 deaths of 72), so the toy keeps the page adder. A board with the toy's own adder part (the fly's sum_avg) is the like-for-like next step.

Count: 2 of 8 modules of the default bug run compiled in the toy (twist, bend), plus the scan hold and override when Scan is on.

## Done when

Each module above either compiles into a board the toy loads (with a parity check against the toy's copy), or has a recorded reason it
stays page code.


## Thread
### 2026-12-12 22:32 · claude:h2egye · open

