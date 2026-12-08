# Project page (GitHub Pages)

Served from this `docs/` folder: Settings → Pages → Deploy from a branch → `main` / `/docs`.

- `index.html`: the field-notes page (hand-written HTML, no build step). Numbers on it come from LOG.md and the result files; update the page when a result changes.
- `critters/index.html`: a **copy** of `walk/web/index.html` (the live demo). After changing the demo, copy it again: `cp walk/web/index.html docs/critters/index.html`.
- Other pages: `tentacle/`, `catalog/`, `lab/`, and `volume/` (`index.html` viewer, `passes.html`, `ribbon.html`, `seams.html`). The landing page lists every page under "Every page on this site"; add a line there when you add a page.
- `media/`: copies of animations from `walk/results/`, plus figures from `walk/site_figs.py` (memory rings, crops of `results/fig_20261204.png`).

## License

Copyright (C) 2026 Thiago Bremm. Free software under the GNU General Public License, version 3 or later (see `LICENSE` in the repository root): you may use, change and share it, and anything built from it must stay open under the same license. It comes with no warranty.
