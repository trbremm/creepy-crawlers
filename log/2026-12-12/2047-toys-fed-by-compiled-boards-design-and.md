## 2026-12-12 20:47 — Toys fed by compiled boards: design and predictions

Owner (12-12 20:44): "Our toys backend should be fed by updated compilations of ongoing research." Role: Integrator for the toy pipeline (AGENTS.md), coordinating with the IR director thread for format changes.

**Found.** Each toy has its own export script writing generated JS into `docs/`. The compiler goes the other way: `volumes/field_board.py` reads the fly's weights from the toy's own export `docs/fly/fly_field.js`. The fly toy builds its five-adder board by hand in page code (`new Adder(FLY_FIELD...)` ×5 with the delays written as "use last tick's o").

**Design.**
- `volumes/toys.json`: per board a wiring file, the shelf sources, the exporters that refresh the compiler's inputs, the variants (seed × density).
- `python -m volumes.toys build|check|verify` (`volumes/toys.py`): run exporters, compile every variant with the existing `compile_board` (IR unchanged), write `docs/<toy>/compiled/<board>.js` (`toy-board-v1`: schedule, weights, Python cell trace, SHA-256 of sources), verify in Node (`volumes/toys_verify.cjs`).
- `docs/style/volumes.js`: browser runtime for the schedule, also loaded by the Node check.
- `.github/workflows/toys.yml`: `check` on push/PR, commit refreshed bundles on main.
- Fly page: field-adder mode runs `Volumes.board(bundle, seed/density)`; the brake keeps the 16-point adder.

**Predictions.** (1) `fly/export_field.py` on Linux torch 2.15 reproduces the committed `fly_field.js` byte for byte (it was made on Windows). (2) The compiled board in the page gives bit-identical trajectories to the old page on all 18 runs (3 seeds × 1×/2× × worlds 751/787/1009 × 20 s), since the schedule's delays are the same "last tick" reads and the cell arithmetic is the same order. I would change my mind about (2) if the runner's step order differs from the page's (level reads this tick's lean). (3) A small weight change in the bundle shows in the parity test.
