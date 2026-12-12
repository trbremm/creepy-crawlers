# Toys fed by compiled boards

The site's toys should run the research as it stands. A toy's brain is compiled from the parts shelf, checked,
and written as a bundle the page runs; CI rebuilds it when the shelf changes. Site page: `docs/toys/`.

```
library/parts/*.pt  ->  exporter (fly/export_field.py)  ->  compiler (volumes/field_board.py, wiring file)
                    ->  docs/<toy>/compiled/<board>.js  ->  page runs it with docs/style/volumes.js
```

## Commands (repository root)

```sh
python -m volumes.toys build                 # exporters + compile + verify; needs numpy, torch, Node 22
python -m volumes.toys build --no-refresh    # compile from the exports already in docs/ (no torch)
python -m volumes.toys check                 # build, then fail if a generated file differs from the commit
python -m volumes.toys verify                # replay the committed bundles only
node fly/toy_board_parity.mjs OLD.html NEW.html OUT.json 20   # does the page behave the same? (fly)
```

CI: `.github/workflows/toys.yml` runs `check` on every push and PR that touches the shelf, the compiler or a
bundle. A stale bundle is a red check; fix it with `build` in a PR. There is no bot commit: on 12-12 one rebuilt
`fly_field.js` on a different runner, the float32 export moved by up to 1e-6 and broke the compiler's fly replay
reference, and bot pushes trigger no other workflow, so nothing caught it (LOG 2026-12-12 21:10).

**Exports are pinned.** An export is not bit-reproducible across machines (CPU and torch build change float32
rounding). So `build`/`check` re-run an exporter only when a source's SHA-256 differs from the one the committed
bundle records; otherwise they compile from the committed export.

## Bundle format `toy-board-v1`

`(window.VOLUME_BOARDS ||= {})[key] = {format, board, compiler, descriptor, sources, variants}`.

- `sources`: every file the board is built from with its SHA-256 (text files with LF line ends), so the page can
  say what it runs (`Volumes.provenance(bundle)`).
- `variants["<seed>/<density>"]`: `program` (the compiler's field-board-v1 flat schedule, unchanged), `part`
  (kernel, seed, density, alpha, weights) and `check` (60 ticks of one cell's Python shelf trace).

## Runtime `docs/style/volumes.js`

`Volumes.board(bundle, '1/2')` returns a runner: `step({port: [x, y], ...})` advances one tick and returns every
output port; `reset()` clears slot history and all recurrent cells; `cells[name]` exposes each cell's last
inputs and output for drawing. Kernels: `fly_field_adder` and `strip` (any part exported by `volumes/strip.py`: one input per field point,
readout on the selected out slice). Geometry between parts mirrors `volumes/mixed_board.py` `geometry()`: dip_x,
dip_y, x_of, y_of, mirror_y, scale, scale_dip, pack, shift, shift_dip, clip, clip_dip, scale_xy, plus, rotate. The same file runs in Node for verification, so the
page and the check share one implementation.

## Verification

Per variant, the whole board through the compiler's Python runner (`portable.FieldRunner` or
`mixed_board.MixedRunner`) and through `docs/style/volumes.js` on 400 ticks of held random inputs with a reset at
200; every output component within 1e-9 (observed at most 7e-16: only tanh/atan2/cos/sin may differ in the last
bit). The `runtime_selftest` boards (strip_fly, strip_glue, strip_mixed, strip_stand) get the same check, so the
runtime is ready for strip parts before a toy uses them. `check` adds the byte comparison.

## Adding a toy

1. Write the board as a wiring file the compiler accepts (`volumes/boards/*.json`).
2. Add an entry to `volumes/toys.json`: key, toy page, descriptor, out, exporters (`refresh`) and their outputs
   (`refreshes`), sources, variants.
3. In the page, load `../style/volumes.js` and the bundle, and replace the hand-built board with
   `Volumes.board(...)`. Keep the old path in git for a parity run like `fly/toy_board_parity.mjs`.
4. Add the trigger paths to `toys.yml` if the sources live outside `library/`, `fly/` or `volumes/`.

## What the compiler still needs for other toys (asked of the IR work, debt/tech)

- ~~Kernels named by shelf part id~~ done for strip parts (PR 184, 188); the vision stack still needs one.
- Weights read from `library/parts/*.pt` (or a torch-free export next to them), not from `docs/fly/*.js`:
  today the compiler reads the toy's own export, the reverse of this pipeline's direction.
- ~~Glue operations on arrows in the wiring~~ done (PR 189, 12-12): the fly's seven wiring gains, half-turns and
  brake twist now live in `volumes/boards/fly_toy.json`.
- Variants (seed, density) as a first-class build parameter instead of a part override.
- Boards that mix kernels (eye ring + adders + loom cell), and different tick rates.
