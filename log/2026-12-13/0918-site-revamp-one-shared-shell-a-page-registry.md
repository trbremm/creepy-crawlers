## 2026-12-13 09:18 — Site revamp: one shared shell, a page registry and a site check

Owner (thread "Revamp the website", 09:03): the site is messy and clunky and Codex's pages diverge; revamp it,
categorize and prioritize, be more visual than textual, plain text except method and research notes, and add a way
to keep the site healthy. Design authority handed over ("I don't want to have to design the website").

**Found.** 75 HTML pages, each with its own inline CSS; three type families (system sans, Georgia, Alegreya);
two kinds of navigation (the `cc-home` pill and BOLT's own link row); three Codex pages on a dark navy theme;
native green meters (pillbug); two mojibake strings in `docs/bolt/recall/run-view.js` ("Firm â€”", "m/sÂ²").
The landing page was one long list of 49 equal buttons in four groups.

**Changed.**
- `docs/style/site.css`: one set of tokens (pyrography wood and burnt ink; washes ember, moss, ochre, sea, plum, ash),
  Alegreya + Alegreya Sans, and `cc-*` components (bar, toy layout with sticky stage, controls, notes, claims, cards).
  Loaded after a page's own style, so the tokens and type win everywhere without rewriting each page.
- `docs/style/site.js`: inserts the top bar (mark = a ring of points with one seam; level tag; parent page; Method, Journal)
  and a "More <level>" row; `data-cc="float"` for full-screen toys (critters, tentacle keep their own Home); `data-cc-more="off"` for app pages.
- `docs/pages.json`: registry of all 74 pages (level, rank feature/card/archive/sub/skip, plain blurb, schematic).
  The 46 landing schematics moved to `docs/style/cards/*.svg`.
- `docs/tools/site.py build|check`: build regenerates the landing cards and `style/pages.js`; check fails on
  unregistered pages, stale landing, missing shell, broken relative links, mojibake. Added to `repo-checks`.
- New landing page (`docs/index.html`, `docs/style/hero.js`): a five-line verse that walks the levels
  (idea, volume, part, creature, method), a canvas of a loop with a seam the reader can place (pulse flips; two seams cancel),
  a moiré of two ring families behind it (the project's origin), a doodle-style bug on the rim; four short beliefs; then the levels.
- Moved all 71 shell pages: removed the `cc-home` snippet, added site.css/site.js. Restyled the three dark Codex pages
  (`biped/two-palms.html`, `biped/third-lift.html`, `bolt/listen-twice.html`, `biped/palm-replay.js`) to the board.
  BOLT live twin (`bolt/course.css`) and pillbug made room for the bar. Fixed the mojibake. `walk/web/index.html` re-copied from critters.
- Guide `docs/style/SITE.md` (levels, voice, look, templates, registry, health) and templates `docs/style/templates/`;
  pointers in AGENTS.md (Codex reads it), CLAUDE.md, docs/README.md. Debt item `debt/tech/2026-12-13-site-health-...` holds the visual half.

**Checked.** `python docs/tools/site.py check`: 74 pages, 0 errors (before the fixes: 136 shell errors and 2 mojibake).
Headless Chromium loaded every page on the new and the old tree at 1280×900: no new page or console errors.
Contact sheets of all 69 screenshots looked at by eye; fixed the dark pages, pillbug's row and BOLT's overflow.
Not checked: phone width and dark mode on every page (spot checks only), the live Pages deploy (next).

**Next.** A poetic "idea" page (owner asked for insights in their style); fold long text on creature pages; bring page
buttons onto `cc-btn` as pages are touched (debt item).

**Added (same PR).** `docs/idea/` ("The idea, at six distances"; owner, 09:10: "Make me happy with your insights in the style"):
six short sections (the burner, two combs, one rule, the doodle bug, the shelf, leaner not bigger), each with its own scene on
one sticky pyrography canvas (`docs/idea/idea.js`, IntersectionObserver switches scenes). Linked from the landing verse and lede.
Registry: a level `idea` with `"landing": false` (no card section; `site.py build` skips it). Checked: 75 pages, 0 errors;
screenshots of all six scenes, no page errors.
