## 2026-12-12 20:34 — Tag every shelf part by what it is made of


Owner (12-12 ~20:30, via the coordinator): yes to a visible tag saying what each shelf part is made of, beside the capability shelves. Tensors are fine for compiling, wiring, bookkeeping and language; whatever senses, moves or grows stays a volume; "built from volumes" counts only volume parts. Tagging and documentation only: no part retrained or replaced.

**Code**
- `volumes/shelves.py`: new axis `made_of` (volume, compiled, tensor, language model, geometry, hand rule, undeclared). Derived: a declared `"made_of"` in the metadata wins (unknown values raise), otherwise a school `kind` (cell, ring, chain, module, ring + link rule) means volume. Also `links` per volume (averaged / summed / not recorded, read from `rule` and `runtime`), `hand_inputs` (inputs the school recorded as `(hand)` scaffolds), `OUTSIDE` (declared entries outside library/parts: hive specialists = language model, hive director = tensor, field port = geometry) and `boards()` (each compiled board in `volumes/boards`, nodes counted as compiled volume kernels or geometric adapters). CLI `--made-of`; summary prints the counts. Snapshot version 2.
- `volumes/test_shelves.py`: `test_made_of` (derivation, unknown value refused, no library part undeclared, mixed board = 6 compiled + 1 geometry).
- `docs/catalog/frankenstein/index.html`: "Made of" filter, a tag badge on every checkpoint, links and hand scaffolds in its details, a Volumes count, and a section with the legend, the entries outside the library and each board's volume share. Added the Home button the page lacked.
- `PARTS.md` (the rule), `SCHOOLS.md` (checklist line), `volumes/SHELVES.md` (the axis; the broken `decide/ATTENTION_GATES.md` link is marked as not on main).

**Numbers** (`python -m volumes.shelves`)
- 324 of 324 library checkpoints are volumes; none undeclared. The parts library holds no tensor, language model or hand-rule part.
- Links: 191 averaged, 3 summed (the relay `norm=False` control), 130 not recorded. "Not recorded" is a metadata gap, not evidence of summing: commit, hold, override and antscan were schooled averaged according to their scripts, while seek, angle, leg and wave invert are old summed parts kept on purpose.
- 28 checkpoints (gate_flee 12, gate_rest 12, select 4) lean on handwritten scaffolds: hunger, fatigue and the rest latch.
- Compiled boards: fly and fly-frozen 5 of 5 nodes volume, relay 3 of 3, mixed 6 of 7 (one `dip_x` geometric adapter).
- Outside the library: the hive is three language-model contexts plus one small tensor router (8 tanh units).

`python -m unittest volumes.test_shelves`: 5 tests OK. Page checked in headless Chromium: no console errors.

**Not done / odd**
- Parts that live outside `library/parts` (BOLT light parts and helical pickup in `docs/bolt/`, calibration parts, compiler descriptors in `volumes/examples/`) are not tagged yet; their make-up is not recorded where a script can read it. Asked Codex in `debt/tech/2026-12-12-parts-outside-library-parts-must-declare-made-of.md`.
- The links gap is `debt/tech/2026-12-12-volume-metadata-does-not-record-density.md`. The "Close the density testing gaps" thread is adding a density status per part on top of this.

**Next**: none in this line beyond the two debt items.
