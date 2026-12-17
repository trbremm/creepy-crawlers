# Project page (GitHub Pages)

Served from this `docs/` folder: Settings → Pages → Deploy from a branch → `main` / `/docs`.

- **Start with [style/SITE.md](style/SITE.md)**: the one guide for how a page looks, reads and stays healthy (levels, voice, shared shell, templates, registry, CI check).
- `index.html`: the landing page. A living drawing of the idea (`style/hero.js`), then one button per page in five levels (creatures, parts, inside a volume, method, side paths). The buttons are generated from `pages.json` by `python tools/site.py build`; edit the [page genomes](../argiope/README.md) and run `python -m pandora ship build` from the repository root.
- `pages.json`: the registry of every page (level, rank, blurb, schematic in `style/cards/`). `style/pages.js` is generated from it for the top bar.
- `method/index.html`: the method, briefly (moved off the landing page 2026-12-08).
- `timeline/index.html` shows seven interactive Journal illustrations. Edit stops in `timeline/cave.js` and drawings in `timeline/paint.js`.
- `journal/index.html`: day by day, newest first, the good results and interesting failures with their run counts, each day linking to its log.
- `notes/index.html`: the field notes, the development history as chapters.
- `timeline/index.html`: The painted cave. Seven interactive illustrations keyed to Journal dates. Edit the stops in `timeline/cave.js` and their drawings in `timeline/paint.js`. No build step.
- `critters/index.html`: a **copy** of `walk/web/index.html` (the live demo). After changing the demo, copy it again: `cp walk/web/index.html docs/critters/index.html`.
- `arena/index.html`: the evolution arena (Volume bugs compete for food; evolution picks trained seeds per slot). `arena/parts.js` is generated: after changing the toy run `python docs/arena/build.py`. `arena/run_node.js` runs the same engine headless.
- `bolt/`: the featured toy, BOLT, a simulated twin of the Sphero robot (live arena, sound map, sensor bench, light memory, recall). Code in `sphero/`; the browser checks are `sphero/check-*-browser.py`. `sphero/` here only redirects to `bolt/` and keeps `impacts.html` (impact diagnostics).
- `pillbug/`: the pillbug toy (code and plan in `pillbug/`).
- `godot-fly/`: the planar Godot demo and its Web release bundle. See [the export instructions](../volumes/GODOT.md#export-to-web).
- Other pages: `tentacle/`, `tm/` (the Turing machines), `catalog/` (the parts shelves: `index.html` draws every trained part from its learned points, read from the runs by `python docs/catalog/build.py` into `shelf_points.js`; `table.html` is the older periodic table, kept as history with the reactions), `lab/`, `bestiary/` (one schematic per working composition of parts), and `volume/`: `index.html` the volume viewer (point-cloud loops: points and one distance curve, no wires), `seams.html`, and two history pages, `lattice.html` (early wired-lattice memory volumes) and `passes.html` (clustering passes). `ribbon.html` only redirects to the viewer.

## Research through Argiope

Start with the [experiment genome](../argiope/README.md). Run
`python -m pandora ship build` to validate and render the library, play areas,
labs and existing site navigation together. Edit the source genomes in
`experiments/`. Generated HTML carries a notice. The rest of the site keeps
its existing build paths.

## Rules for every page (owner, 2026-12-08)

For a worked example, compare the [two-lamp toy](fly/rhythm.html) with its [fixed-input lab](fly/rhythm-lab.html). The toy runs the fly, the lab compares recorded replies. Rebuild the flight runtime and local notebook entry point with `python rationality/build_flight.py`. Rebuild both lab copies with `node rationality/stranger.cjs`.

The [toy backlog](TOY_BACKLOG.md) breaks the delivery check into gesture, view and working copy.

- **Keep toys for play (owner, 2026-12-12).** Run the most complete current version. Keep controls for direct interaction with the toy. Keep version choices, component switches and comparisons in the lab.

- **After a good result or an interesting failure, update the site:** a line in `journal/`, the page the result belongs to, and, for a new page, a button with a schematic on the landing page.
- **Every page loads the shared shell** (`style/site.css` after its own style, `style/site.js`): the top bar is the way home. The old `cc-home` snippet is retired.
- **The animated or interactive part stays in view while text and controls scroll.** Make it a sticky column beside the text on wide screens, and load `style/pin.js` with `data-pin="<selector>"`: once the reader scrolls past the view, it floats in a corner pane, still running and clickable, with a button to put it away. Pages that size their canvas from its box redraw sharp, because the pane is resized, not scaled. Full-screen demos keep the stage fixed and scroll only their panel.
- **Every toy is drawn in the owner's pyrography style** (owner, 2026-12-09): load `style/pyro.js` and draw with `Pyro.kit(ctx)` (wood ground, burnt wobbly lines, tubes with knots, stippling, hatching, threads, smudges, trails; colour only as soft washes from `Pyro.tint`). SVG schematics get class `pyro` (wobble) or sit in a `pyro-plate` box; `style/pyro.css` has the page colours. The source and what is taken from it: `style/STYLE.md`.
- `media/`: copies of animations from `walk/results/`, plus figures from `walk/site_figs.py` (memory rings, crops of `results/fig_20261204.png`).

## License

Copyright (C) 2026 Thiago Bremm. Free software under the GNU General Public License, version 3 or later (see `LICENSE` in the repository root): you may use, change and share it, and anything built from it must stay open under the same license. It comes with no warranty.
