# Project page (GitHub Pages)

Served from this `docs/` folder: Settings → Pages → Deploy from a branch → `main` / `/docs`.

- `index.html`: the landing page, which explains the method (volumes, shared rules, shape, schools, parts and ports, composing, limits). Hand-written HTML, no build step.
- `notes/index.html`: the field notes, the development history chapter by chapter (moved off the landing page 2026-12-08). Numbers on both pages come from LOG.md and the result files; update them when a result changes.
- `critters/index.html`: a **copy** of `walk/web/index.html` (the live demo). After changing the demo, copy it again: `cp walk/web/index.html docs/critters/index.html`.
- Other pages: `notes/`, `tentacle/`, `catalog/`, `lab/`, `bestiary/` (one schematic per working composition of parts), and `volume/` (`index.html` viewer, `passes.html`, `ribbon.html`, `seams.html`). The landing page lists every page under "Every page on this site"; add a line there when you add a page.
- `media/`: copies of animations from `walk/results/`, plus figures from `walk/site_figs.py` (memory rings, crops of `results/fig_20261204.png`).

## License

Copyright (C) 2026 Thiago Bremm. Free software under the GNU General Public License, version 3 or later (see `LICENSE` in the repository root): you may use, change and share it, and anything built from it must stay open under the same license. It comes with no warranty.
