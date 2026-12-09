## 2026-12-09 08:16 — Vivarium: floating isometric island for the critters toy (prototype)

Owner (07:00, thread "Turn toys into floating isometric vivarium and aquarium"): toys to a 3D isometric view; land = vivarium, water = aquarium, each a floating isolated universe like their painting (floating chunk of land, tree, soil and roots crumbling underneath), but isometric. 07:02: platforms surreal and interesting; the user must be able to rotate. 07:08: the owner's reference drawings never go into the repo (written rules + procedural drawing instead); 07:15: exception, the critters doodle page goes in.

**What changed (drawing only; no simulation, brain or world rule touched)**
- `walk/web/index.html` (copied to `docs/critters/`):
  - Tilt 0.62 -> 0.9553 rad (true isometric: ground squashed by 0.577).
  - The view turns: `ROT` (eased), world -> screen through a rotation; height is drawn along the world vector U = (-sin ROT, cos ROT) instead of +y. `P3`, `PH`, `lifted`, the `g.translate(0, dz)` sites, contours, downhill strokes, the land wash (per-pixel inverse lift), ground marks (built in a frame along V and U), stones' tops and the loose twigs all follow U.
  - Shapes with the height baked in (relief tiles, wash, ground-mark tiles, wood, twigs) are rebuilt when the turn moves by more than 0.05 rad (`rebake`; wash at half resolution while turning). Relief + wash cost about 40 ms.
  - Culling by a circle `VR` round the camera; back-to-front sorting by the turned depth; tap, pan and `onScreen` go through the turn.
  - Buttons: turn left/right (45 degrees; Q/E 15 degrees; two-finger twist), whole vivarium / back to the bug. Zoom range down to 0.08. On arrival the page shows the whole vivarium for 3 s, then eases down to the bug.
  - The sea is now a ring of water held on the chunk (shore to shore + 14 m); wave marks beyond 11 m dropped.
- `docs/style/vivarium.js` (new, shared by the coming terrain and water conversions): sky, chunk underside (15 soil rings, hatched per layer and sector, darker with depth and away from the light), strata lines, nervous outline, roots, falling crumbs, waterfall with spray, 5 drifting islets (one upside down), the tree on its own islet tied by root threads.
- `docs/style/pyro.js`: new pen tools from the owner's ink drawings: `hatchPoly` (clipped, broken, optional cross layer, clipped to the view), `nervous` (re-stroked contour), `scribble` (loops).
- `docs/style/STYLE.md`: written rules read from ~30 owner drawings (not in the repo), and the vivarium section. `docs/style/owner_critters_doodle.jpg`: the owner's critters doodle page (owner asked for it to be in the repo).

**Checks**
- Playwright, headless Chromium 1200x900: no page errors; whole view, turned views (45/90/135 degrees) and close-ups look consistent (heights stand up along the screen's vertical at every turn).
- Cost: with the hatching clipped to the view, `Vivarium.below` ~25 ms/s and `front` ~27 ms/s of frame time at mid zoom (headless software rendering; ~12 fps headless before and after, 19 at the old default view). First version without clipping took 2 s per 2 s at mid zoom (hatching lines 10 000 px long): fixed.
- `docs/arena/parts.js` (generated from this page) does not pick up any drawing code; rebuilding it only showed older unrelated drift, so it was left alone.

**Not done / next**
- Waiting for the owner's look at the screenshots before converting the terrain arena and the water toy (aquarium).
- Bugs are still drawn the old way; inking them like the doodle page (scribbled black bodies, spiky legs, loose wings) is a separate step.
- At the whole-island zoom the stones read as dark rings; could simplify the far drawing.

**Merge note (08:20).** `main` meanwhile made `walk/web/page.html` the source of the toy (`build.py` -> `out/index.html`, which inlines `docs/terrain/adders.js`; LOG 2026-12-09 07:53). The vivarium changes were applied to `page.html` (patch, 25 of 27 hunks clean, the `draw()` block by hand), the page rebuilt, and `out/index.html` copied to both `docs/critters/index.html` and `walk/web/index.html`. Re-checked in Playwright after the merge: no page errors, whole view and turned views as before, the library bug's eye ring + danger eye still on.
