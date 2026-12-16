# Two-lamp handoff verification

Independent check of the pool lead [A second lamp can take over pursuit by continuing the first lamp's rhythm](../../../debt/pool/2026-12-13-a-second-lamp-can-take-over-pursuit-by.md). Verdict and numbers: [log 2026-12-16 22:24](../../../log/2026-12-16/2224-two-lamp-rhythm-fly-handoff-verified-on-fresh.md).

`world.cjs` loads the toy's own `docs/fly/rhythm-board.js` in Node (no deformable-material layer) and flies the `docs/fly/rhythm-world.js` loop with a chosen reader seed (tied detector, bearing and cadence k), fly body seed, lamp layout, gap sequence, handoff plan, optional cadence reset and an optional forced-open rhythm port.

- `node rerun.cjs`: the 12-13 toy numbers (swap 1964 ms and the rest), exactly.
- `node run.cjs`: 12 fresh worlds (seed 20261216) × 3 readers × 3 bodies × 9 arms → `results.json` (refuses to overwrite). `node summarize.cjs` prints the table.
- `node gate.cjs`: when the gated cue closes and reopens after the handoff → `gate.json`.

The pilot, hunger, contact and flash timing are the toy's handwritten scaffolds; the readers and adders are frozen.
