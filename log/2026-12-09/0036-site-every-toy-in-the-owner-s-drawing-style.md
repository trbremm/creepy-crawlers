## 2026-12-09 00:36 — Site: every toy in the owner's drawing style (shared pyro.js kit)


Owner's ask (thread "Give all toys the person's drawing style"): "All toys should have my drawing style".

**The style.** Already documented in `docs/style/STYLE.md`: the owner's pyrography board (spider and moth on a web, burnt into pale wood). Critters (`walk/web/`) and the tentacle (`walk/tentacle_toy/ink.js`) were drawn in it; the other toys were plain flat canvases.

**Code changes**
- `docs/style/pyro.js` (new): the style as one shared kit, generalised from the tentacle's `ink.js`. `Pyro.kit(ctx)` → ground (wood board, cached), line/seg/curve, circle, ball, stipple, stippleRect, hatch, tube/leg, knot, thread/grid, smudge, trail, arrow, label, wash, plate; `Pyro.ink`, `Pyro.tint` (soft washes); an SVG wobble filter for `svg.pyro`.
- `docs/style/pyro.css` (new): page colours (wood / charred board), `.pyro-plate` for SVG schematics on the board in both modes.
- Redrawn with the kit: `docs/fly/` (room as threads, burnt path, smudged wings, adder board), `docs/arena/` (field as threads, bugs as tubes with knotted legs and a species wash, food seeds, spiders), `docs/tm/` (tape burnt and hatched, head as burnt arrow), `docs/vision/` (eye ring, units as smudges), `docs/tentacle-skin/` (arm as tube, ball, segment bars), `docs/catalog/` (bench dials and trace; shelf SVGs get the wobble), `docs/lab/` (shared board, food seeds), `docs/schools/` (board, stippled nodes), `docs/volume/` index, seams, lattice, passes (board, burnt outlines, stippled points, warm palette), `docs/bestiary/` and landing buttons (`pyro-plate`).
- Rule written into `CLAUDE.md`, `SCHOOLS.md` (recipe + checklist), `docs/README.md`, `docs/style/STYLE.md`; journal line.

**Checks.** Headless Chromium (Playwright) on every changed page at 1280×860 and 390×844: no page errors or console errors on any of them (fonts from Google not counted, the container has no internet). Screenshots looked at for fly, arena, tm, vision, tentacle skin, shelves bench and units, volume viewer, seams, schools, landing (light and dark).

**Not changed.** Critters and tentacle keep their own (older) copies of the same drawing code; they could later be switched to `pyro.js`. Charts (arena history, volume curves) keep plain lines on the board.

**Next.** New toys (water, spider, grasshopper, …, being built in other threads) should load `pyro.js`; I will tell those threads.
