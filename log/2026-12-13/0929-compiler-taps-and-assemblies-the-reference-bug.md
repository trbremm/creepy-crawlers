## 2026-12-13 09:29 — Compiler taps and assemblies: the reference bug's cord and clock compile

Director, volume compiler (owner 09:11, "another serious push"). Target: the reference-bug modules the compiler could not take (debt/tech/2026-12-12-reference-bug-modules-the-compiler-cannot-take.md, items 1 and 2: chain pieces, clock ring).

**Prediction.** compose.Chain and compose.Ring are one port.Strip each; exporting the whole strip at 1x (DenseStrip = port.Strip at 1x, checked: W, base, A, fw, rd identical, max diff 0.0) and wiring the joins in the board one tick late should reproduce the bug's runtime to rounding. Would change my mind: a parity error above 1e-12 in float64.

**Code.**
- Taps (volumes/mixed_board.py, portable.py, mixed_native.py): a multi-output part runs once per node; `<part>@<slice>` reads another out slice of the same node's state on the same tick (must be wired to that part's node, no delay). Replaces the duplicate-node trick of PR 195 at 1 cell run instead of k; on the gear board the tap version gives bit-identical outputs (test `Taps`). Native C++ too.
- Assemblies (volumes/strip.py `export_assembly`, volumes/assemblies/*.json): `{"kind": "chain", "pieces": [[part, n], ...]}` or `{"kind": "ring", "part", "n"}`, exported as one strip pinned to every piece's checkpoint (`sources`), every field slice an input, every part slice (and a ring's field slice) an output. `<id>@1x` pieces are baked by library/fieldpart.py as the bug runs them.
- `switch` geometry op (flag ≥ ½ picks the first arrow): the ring's time switch comes from the body.
- volumes/door.py: a board part that is an assembly passes the door only if every piece does (small change in the IR thread's file; noted to them).
- `strip.load` without `"out"` on a multi-output part now gives its first out slice (PR 195 refused it).

**Numbers** (float64, one assembly each, probe drives and the bug's own runtime):
- held/libbug_cord.json (bug B cord, 8 segments: frelay_L1H3_s3@1x x4, join, frelay_L1H3_s1@1x x4) vs compose.Chain fed last tick's steer: < 1e-12 on all 4 probe cases. Verify 1.1e-16; native 4.4e-16.
- held/libbug_clock.json (bug B clock, 7 x wave_invert_s2, kick (sin(pi t/8), 0) for t < 8 then closed) vs compose.Ring for 64 ticks: < 1e-12, still ticking after the kick (swing > .5 over ticks 32-63). Verify 1.1e-16; native 1.1e-16.

**Held, not shipped.** Both boards stay in volumes/held/: the board gate refuses them (frelay_L1H3_s1/s3 not marked ready; wave_invert_s2 summed). Shipping them needs the pool lead on the field relay in the critters bug verified, and the bug's clock and wave moved to wave_invert_field_s* (ready, averaged) after a body test.

**Not done.** Eye ring (bearing/steer on bug/vol.py Ribbon), legs (summed), danger adder like-for-like. The toy (walk/web/libbug.js) still runs the cord and clock itself; loading these boards in the toy is the toys pipeline's step once they ship.
