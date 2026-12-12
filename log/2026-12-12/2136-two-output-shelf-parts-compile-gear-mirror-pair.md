## 2026-12-12 21:36 — Two-output shelf parts compile: gear mirror pair and millipede leg pair

Director, volume compiler. Follows the Stand board (PR 191).

**Design and prediction.** Parts with two out slices (gear_avg_s1_r/s7_r: gear on slice 2, back-steer on slice 3; leg_s3: swing on slice 1, lift on slice 2) were the next refusal of the strip kernel. Rather than give the engine multi-output nodes, a board selects one output per node (`"out": <slice>`); two nodes of one part fed the same inputs run the same recurrent state, so together they give every output exactly, at the cost of running the cell once per output. Prediction: the export at density 1 equals the body's own runtime (port.Strip) to rounding, and the glue in the wiring (mirror pair, decoding, side flip, pose field) reproduces reverse.py and school.py exactly. Would change my mind: any difference above 1e-12 against the live runtime.

**Code.**
- volumes/strip.py: plan() accepts several distinct out slices; export writes the readout of every out slice and the replay records each (`s2`, `s3`); `load` requires `out` for a multi-output part and refuses an `out` that is not an out slice. One-output exports are byte-identical (no `out_slices` key).
- volumes/mixed_board.py, mixed_native.py: new exact geometry op `plus` (v + u). (`add` is taken: boards name the learned fsum adder `add`.)
- volumes/boards/strip_gear.json: GearCell as wiring: 4 fields mirrored by `scale -1` + `mirror_y`, 4 cell nodes (2 outputs x straight/mirrored), `plus`, `scale 1/2`, `x_of`; k = (clip(x, 1) + 1) / 2 = clip((x+1)/2, 0, 1). Ruler and the sign decision stay in the body.
- volumes/boards/strip_legs.json: one segment's leg pair: (wave, steer) packed, right leg through a half turn, pose (angle·5/3, 2·lift − 1) (AMAX = 0.6, walk/crawl.py), 4 cell nodes.
- volumes/shelves.py `links`: a school that records `"avg": true` (library/reverse.py, antscan holds/overrides) now counts as averaged links; strip.py uses the same function. 7 ready parts were labelled "not recorded" or "summed": gear_avg_s1_r/s7_r, hold_d97_avg_s2/s3, override_avg_s1/s2/s3. At density 1 the averaged and summed DenseStrip weights are identical (max diff 0.0), so their d1 exports did not change; only the `links` label was corrected (no re-export). At density 2 they differ by up to 0.99, so an export at another density would have been wrong before the fix.

**Numbers** (fixed probe drives: quiet, pulse, drive, steps, 32 ticks each; density 1; one checkpoint per part).
- port.Strip (the runtime reverse.py and leg_rollout use) vs export replay: gear s1 1.1e-16, gear s7 1.7e-16, leg_s3 2.2e-16.
- strip_gear board vs reverse.pair_run on port.Strip (float64): < 1e-12 (test `TwoOutputs.test_gear_board_matches_the_live_cell`, runs where torch is installed).
- strip_gear verify: 21 operations, 2 parts replayed against the school runtime, max error 1.8e-16; native 2.2e-16, reset passed.
- strip_legs verify: 18 operations, max error 1.2e-15; native 1.9e-15.
- Board glue vs formulas written out again (torch-free tests): < 1e-12 for both boards.
- Strip kernel: 75 of 103 ready parts fit (72 before). Door: 42 of 103 through (links fix).

**Caveats.** Replay on fixed inputs only, no live body. The gear cell missed its own label-accuracy bar (.80) with every seed; it is ready because it beat the hand back-up rule in crevice and wedge. leg_s3 is a summed part that holds at 1x only. The two-node trick costs one cell run per output; a real multi-output node would halve that.

**Next.** Retire fly.json / fly-frozen.json / mixed.json once the fly toy runs strip_fly; tell the toys thread about `out` and `plus` for the JS runner.

### Addendum 21:45: leg board moved out of boards/

The board gate (PR 194, owner decision D1: `python -m volumes.door --boards --strict --match 'strip_*.json'`) failed on strip_legs.json because leg_s3 has summed links. No averaged leg part is ready (leg_avg_s1..s6 are not). The leg-pair wiring now lives in volumes/test_strip.py as a test descriptor, so the two-output compiler path stays tested; boards/strip_legs.json is removed. A shipped leg board waits for an averaged leg part on the shelf. strip_gear passes the gate.
