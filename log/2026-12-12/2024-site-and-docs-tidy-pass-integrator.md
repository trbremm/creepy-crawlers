## 2026-12-12 20:24 — Site and docs tidy pass (integrator)


Owner 12-12 20:17: "Let's tidy up our website and update documentation." Integrator pass on `docs/` and the top-level docs. No research run; no change of direction or rule. Branch `codex/drfrankenstein-volumes` left alone (owner: not yet).

**Site audit** (all 58 `.html` pages under `docs/`, Godot bundle excluded; scripts kept in the thread, not committed):
- Local links and assets: 0 broken.
- Pages with no Home button: 16. Seven already had their own link home (BOLT twin, light loop, sphero impacts, volume comparison and moire, plus two build fragments). Nine had no way home: 8 BOLT sub-pages and `tentacle/capsule-shear.html`. They got the standard `cc-home` button (PR 163).
- Pages not linked from anywhere: 6, all expected (bend `results.html`/`template.html` and `terrain/results_note.html` are build fragments, `sphero/index.html` and `volume/ribbon.html` redirect, `vivarium/sketch.html` is the 12-09 concept sketch).
- Live views: on every page with a canvas, after scrolling to the bottom at 1280×800 the main canvas was still on screen (Playwright). The BOLT pages and pillbug do it with their own sticky layout rather than `pin.js`.
- Browser checks after the change: `sphero/check-{duet,eye,habit,light,loop,sound}-browser.py` pass. `check-curved-browser.py` needs a URL and Chrome; not run.
- Journal: the 10, 11 and 12 December headings did not match their entries; rewritten. The 9 December antennae block sat inside the 8 December article; moved.
- Honesty: the landing BOLT card now says the toy is a simulated twin not yet checked on a real robot; the BOLT page's "First real BOLT recording" link pointed at a guide for when the robot arrives, now named so.

**Docs:**
- `README.md`: folder table covered 9 of 30 folders; now lists sphero, pillbug, volumes, library, fly, bug, biped, memory/neurons/decide, vision/water/spider/hopper, energy/tm, agent_shelf, rationality. Lab notebook list adds BACKLOG, debt, AGENTS.
- `CLAUDE.md`: "What is here" gains the same missing folders (one line each).
- `ROADMAP.md`: lines 3f–3h (BOLT, pillbug, hive) moved up next to the other 3x lines; line 2 status was "active in another session", but its branch was last touched 12-08; line 6's site description (landing page "explains the method") replaced by the current button grid.
- `docs/README.md`: adds `bolt/`, `pillbug/` and the `sphero/` redirect.
- Markdown links in the root docs, `debt/`, `volumes/README.md`, `sphero/README.md`, `pillbug/PLAN.md`: none broken, anchors included.

**Left as found, already in the debt channels:** PARTS.md reference parts with no density line, BOLT real-floor trials, the owner's vision ladder and vivarium lines without work.
