## 2026-12-12 21:03 — Generic strip kernel: 50 ready shelf parts compile


Director "Direct the volume compiler" (owner 20:52: Codex has stopped working on the compiler; Claude owns it). Stage 3 of `volumes/PLAN_ir.md`, agreed by Codex in debt/tech 20:50 (keep pinned checkpoints and school replays, refuse unsupported conversions).

**Design and prediction (written before the export run).** One exporter for any shelf part that is a DenseStrip strip with one out slice: field slices are inputs, the out slice is the output. Prediction: about 50 of the 93 ready parts fit (23 FPP, 17 FPF, 15 chains, per the IR thread's count), and each replays its own school runtime through the compiler at float64 to ~1e-16, since the compiler's runner is the same arithmetic. What would change my mind: an error above 1e-10 on any part (a layout or input-order bug), or a probe replay that stays at zero (a dead export).

**Code.**
- `volumes/strip.py` (new): `list` (which parts fit and why not), `export` (weights + school replay, needs torch), `load` (checks the checkpoint SHA-256 at every build), `unit_descriptor`.
- `volumes/portable.py`: `FieldRunner` runs any number of field inputs and any readout slice; the two old kernels map onto the same form in the same summation order.
- `volumes/native/field_board.cpp` + `native_board.header`: one generic C++ kernel (per-point field writes, ports of width 1 or 2, packed layout when widths differ).
- `volumes/field_board.py`: `{"kernel": "strip", "id": ..., "density": ...}`; `shelf_relay` and `fly_field_adder` stay as aliases.
- `volumes/artifacts.py`: a strip board's artifact carries the part's school replay (`part_replay`, re-checked by verify) plus board probe cases recorded from the portable runner (they pin the board for native and toy backends; they do not test the part again).
- `volumes/boards/strip_relay.json`: the relay board on the generic kernel. CI runs `volumes/test_strip.py` and builds it natively; CI paths now cover `library/parts/**`.

**Run.** `python -m volumes.strip export --ready` (density 1, numpy default_rng(0) placement, Linux, torch 2.15 CPU): 50 exports, 2.6 MB, 2.4 s.

**Numbers.**
- Fit: 50 of 93 ready parts (as predicted). Refused: gear and leg (two out slices), steer/bearing/choose (rings of columns), habituation and tentacle parts (no strip layout), field-part clouds `wave_body_field*`, `fin_sup_field*`, `effort_lp94`, `fsum_L1H3` (CloudStrip, next), tensors.
- School replay through the compiler: all 50 within 1e-10; max errors seen 1.1e-16 to 4.4e-16 (4 cases x 32 ticks x 2 with reset each). Native C++ for relay, sum, seek_v2 (P F P P layout) and gate_flee (arrow in, dip out): max 4.4e-16.
- Old boards unchanged through the rewritten runner and native kernel: relay, fly, mixed all verify and build natively at 1.1e-16.
- Strip relay vs the old hand relay export of the same checkpoint: max 8.3e-9 apart. Both read the same `.pt`; the old export's float32 weights were computed on another torch build (max weight difference 3.0e-7). So weights are reproducible across machines only to float32 rounding; each export's replay is made from the same weights, so the check stays exact.
- Sanity on what the parts do (probe drives, not their bars): compiled `sum_avg_s1` adds its two arrows one tick late with RMSE 0.057 on the smooth drive (bar 0.06), 0.019 on steps; `relay_avg_s3` follows a held step one tick late.

**What this is not.** Fixed-input replay of single parts at density 1 only. No part was tested at other densities here, no live body, and 'pair' parts (hold etc., used as mirror pairs) export the single cell; the board must wire the pair. The door's `compiles` count still reads 1 until `door.exported_ids()` reads `volumes/boards/strip/` (IR thread's file; asked).

**Next.** (1) Mixed boards with any strip parts by name, so creature boards can be wiring files. (2) The fly adder on the shelf via the strip/cloud exporter, so the toys stop reading the toy export (debt/tech/2026-12-12-compiler-reads-fly-weights-from-the-toy-export.md). (3) A CloudStrip (field part) kernel for the 9 cloud parts. (4) Exports at ½x, 2x, 3x for parts whose density block says they pass.

### Addendum (same PR): mixed boards take any strip part by name

`volumes/mixed_board.py` is now generic: `parts` maps an operation name to a part; strip parts may take any name and get their export's port types; `shelf_relay` and `fly_field_adder` stay keyed by their own names (the mixed fly board is unchanged and still verifies at 1.1e-16, natively too). Every part must sit on a live path; adapter names are reserved. `mixed_native.py` emits one C++ namespace per part. Mixed artifacts with strip parts carry each part's school replay.

Example board `volumes/boards/strip_mixed.json`: relay_avg_s3 carries `a`, wave_invert_s2 flips `b`, both enter sum_avg_s1 through `dip_x`. Prediction: output ≈ a − b two ticks late. Result on the four probe drives (32 ticks each, from tick 4): RMSE 0.009 quiet, 0.017 pulse, 0.036 smooth drive, 0.090 steps (the jumps cost most); the inverter alone tracks −b one tick late with RMSE 0.007–0.010. School replays of all three parts through the board build: max 1.2e-16; native C++ batch of 2: max 2.2e-16. Same caveats: density 1, fixed inputs, no body.
