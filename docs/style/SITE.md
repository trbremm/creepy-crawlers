# The site: how a page looks, reads and stays healthy

This is the one guide for every page under `docs/`, whoever writes it (Claude, Codex or the owner).
The drawing style itself is in [STYLE.md](STYLE.md); this file is about pages.
Adopted 2026-12-13, when the owner handed the site's design over: "be more visual than textual",
"text should be general person friendly, with only the method and research notes being more elaborate".

## What the site is for

The owner's question is philosophical: can lean, legible designs help us understand cognition?
The site is not a results table and not a product page. It should let a curious person *see* that
small rules repeated in space become shapes, shapes become parts, parts become animals, and that the
animals show something about wanting and choosing. It should also show plainly what failed.

## Five levels, one per page

Every page belongs to one level. The landing page is ordered by them; the top bar shows the level of
the page you are on, in its colour wash.

| Level | Wash | What a reader gets | How it is written |
| --- | --- | --- | --- |
| idea | ember | the bet in one breath | a few lines, almost a poem (landing page only) |
| creatures | moss | an animal to poke | toy first, then three short plain paragraphs; details folded |
| parts | ochre | a skill on the shelf: what it hears, what it says | one picture of the part, a claims table with run counts |
| volume (inside a volume) | sea | points, rules and shape | animated steps, a slider that changes the shape |
| method | plum | how we work, the notebooks | may be long and exact: method, schools, journal, notes, labs |
| archive (side paths) | ash | older toys, dropped ideas | kept as they are; say why they are archived |

## Voice

- **Say what the animal does, in plain words.** "BOLT backs away from a second knock", not "the late-repeat
  brake fires at gap 45". Titles name a behaviour or a question ("Knock twice", "Who gets the next flash?").
- **One idea per sentence; short paragraphs.** A toy page shows at most about 120 words before the toy.
  Everything else goes below it or into `<details class="cc-more-text">`.
- **Every claim carries its count.** "8 of 8 starts, 3 seeds". Say "lead" when it rests on one seed or one world.
  Say what failed in the same tone as what worked.
- **Poetry in small doses.** A line on the landing page, a caption, a title. Use images from the
  workbench: wood, ink, burns, threads, crumbs. Never decoration for its own sake.
- **Only the method level is elaborate.** Method, schools, journal, field notes and labs may be long,
  exact and full of numbers. Everything else links to them.
- No Game of Life anywhere as a training or test ground (owner rule). The 3-D vivarium is dropped.

## Look

- **Load the shared shell after the page's own `<style>`:**
  ```html
  <link rel="stylesheet" href="../style/site.css">
  <script src="../style/site.js" defer></script>
  ```
  `site.css` sets the colours, the type (Alegreya for titles, Alegreya Sans for text) and the `cc-*`
  components. `site.js` adds the top bar (home mark, level, parent page, Method, Journal) and a
  "More …" row of the other pages on the same level. Don't redefine `--bg --panel --ink --mute --line --acc`.
- Full-screen toys use `<body data-cc="float">` (no bar; a small round mark if the toy has no way home).
  App-like pages that fill the window add `data-cc-more="off"` and leave a grid row for the bar.
- **Draw with the kit** (`pyro.js`, see STYLE.md): wood ground, burnt lines, stippling, hatching, washes.
  Colour only as soft washes: `Pyro.tint(...)` on canvas, `var(--moss)` etc. in CSS. No bright UI defaults
  (green meters, blue links, system buttons): `site.css` already restyles native meters and ranges.
- **The live view stays in sight** while text and controls scroll: use the `.cc-toy` layout
  (a sticky `.cc-stage` beside `.cc-side`) or `pin.js` with `data-pin`. Full-screen toys keep the stage fixed.
- Buttons: `.cc-btn` (`.on` or `aria-pressed="true"` when chosen), groups in `.cc-seg`, rows in `.cc-row`.
  Notes: `.cc-note`. Claims: `table.cc-claims` (`.ok`, `.fail`). Kicker, title, lede: `.cc-kicker`, `.cc-title`, `.cc-lede`.

## Start a page from a template

- [templates/toy.html](templates/toy.html): a creature or part toy (live view + controls + short text).
- [templates/read.html](templates/read.html): a reading page (method, notes, results).

Copy one into its folder, keep the relative paths (`../style/…`), then register it.

## Register a page through Pandora

Write the route in the [page genome](../../argiope/README.md) under
`experiments/site/`. Argiope generates `docs/pages.json` from these routes.

Every `.html` file under `docs/` has one entry:

- `"rank": "feature"` or `"card"`: on the landing page in its level, with a `title`, a plain `blurb`
  (under 170 characters) and a schematic `card` (`style/cards/<name>.svg`, 240×120, drawn with the
  card vocabulary: `ln`, `part`, `port`, `hand`, `wire`, `dt`, `seam`, `body`, `leg`, `food`, `tx`). Use
  `"image"` only for an existing picture.
- `"rank": "archive"`: in "Side paths", folded at the bottom of the landing page.
- `"rank": "sub"` with `"parent"`: a page that belongs to another (BOLT's rooms, a toy's lab).
- `"rank": "skip"` with `"why"`: redirects, frames inside another page, fragments. Not checked for the shell.

Then run `python -m pandora ship build`: it rewrites the landing page's cards and `style/pages.js`
(which the top bar reads). Never edit the cards inside `index.html` by hand; edit the page genome.

**Featured** creatures and parts are the most alive and most complete. When a new toy outgrows a
featured one, swap the ranks in the same PR as the result. Move pages whose line is dropped to `archive`.

## Keep it healthy

- **CI:** the required `repo-checks` job runs `python docs/tools/site.py check`. It fails when a page is
  missing from the registry, the landing page or `pages.js` is stale, a page lacks the shared shell, a
  relative link or asset is broken, or a file holds mojibake (UTF-8 text decoded twice, which turns a dash into three odd letters).
- **With every result** (owner rule): add a journal line, update the page it belongs to, and keep the
  landing card current (title, blurb, schematic, rank).
- **When you touch an old page,** leave it a little closer to the templates: move its own colours onto
  the tokens, fold long text into `cc-more-text`, use `cc-btn` for its buttons.
- **What CI cannot see:** looks. Before merging a new or changed toy, open it at desktop and phone
  width in light and dark mode and try the controls. The visual debt is tracked in
  `debt/tech/` ("site health"); add what you notice there.
