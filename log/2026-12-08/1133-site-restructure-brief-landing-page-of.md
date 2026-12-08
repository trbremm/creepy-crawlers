## 2026-12-08 11:33 — Site restructure: brief landing page of schematic buttons, method and journal pages, view stays in sight while text scrolls


**Owner:** "make the landing page more brief and illustrative. Put representative schematics as a button for each interesting page. And move all documentation to a brief page and have a page with journals. Instruct every worker from now on to update the page after good results, or interesting failures", and "make it so that layouts always keep the animated or interactive part independent from scrolling of the text content or controls". Also: the Turing machine page was not on the landing page.

**Change.**
- `docs/index.html`: now only a short header and 13 buttons in four groups, each with a small SVG schematic (seams, Turing machine, critters, tentacle; bestiary, periodic table, lab; volume viewer, passes, looping volumes; method, journal, field notes).
- `docs/method/`: the method text from the old landing page, shortened (figures except the seams animation and the code block dropped).
- `docs/journal/`: new. One block per day from 11-30 to 12-08, newest first, with the main results (✓) and instructive failures (✗, ~) and their run counts, copied from the log headings; each day links to its log on GitHub.
- `docs/style/pin.js`: new. Once the reader scrolls past a page's live view, it floats in a corner pane (resized, not scaled), still running and clickable, with a button to put it away. Loaded on `volume/` (all four), `tm/` and `lab/`; on the wide two-column pages (seams, Turing machine, looping volumes) the view is also a sticky column beside the text. `critters/` and `tentacle/` already keep the stage fixed and scroll only their panel. Reading pages (notes, catalog, bestiary, method, journal) keep their figures inline.
- `CLAUDE.md` and `docs/README.md`: the two rules (update the site after good results or interesting failures; keep the live view in sight) and the new page map. Back links on `catalog/`, `lab/`, `notes/` point to the method page.

**Checked** in Chromium at 1100–1200 and 390 px: the landing grid, and each page with pin.js scrolled to 35% and 75% (no script errors; the pane appears only when its view is off screen and no later view is visible).
