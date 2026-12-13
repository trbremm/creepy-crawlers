## 2026-12-13 09:55 — Site page by page: lighter tentacle, top-view pillbug with hills


Owner asked (09:49): go page by page; tentacle lighter on phones (start with 1 arm, add/remove buttons, side view default); pillbug: drop the 3-D view, top view only with visible slopes, add slopes without retraining, icons for arena choice; toys brief and visual about the question each asks.

## Changes
- `docs/tentacle/index.html`: starts with 1 arm (was 4), `−`/`+` buttons rebuild 1–4 arms; side view is the default and drag is off there; "Turn the tank" toggles the old tilted view; normal top bar (was float).
- `docs/pillbug/view.mjs`: 3-D relief view removed (`spatial-view.mjs` deleted; the simulation is still 3-D). Plan view draws slopes: burnt shade on sides turned from the light (upper left), pale glow on lit sides, dotted contour threads every 2 cm.
- `docs/pillbug/sim.mjs`: new arena `hills` (two smooth mounds 10 and 12 cm, one 6 cm hollow, no gravel), `spatial: true` so the rolling shell uses the slope twin. Frozen parts only, nothing retrained.
- `docs/pillbug/index.html`: arena chosen with 8 icon buttons (Hills default); camera and camera-angle controls gone. `view-offline.js` rebuilt (`python pillbug/build.py --offline`).
- Site shell: question chip in the top bar (`question` in `docs/pages.json`, 37 pages). Long intros on 11 toy pages fold after the first sentences (`details.cc-fold`).

## Hills check (node, /tmp probe, BOLT 4 s brain, goal far shelter [2.55, 0.82], 60 s cap)
3 world seeds (12, 31, 57) x 3 brain seeds = 9 trips: 9/9 reach shelter in 11.1–13.4 s (smooth ground: 6.2–6.6 s, hillside: 18.3–34.8 s). Body height peaks 11.5–13.4 cm (smooth 5.0 cm), so the route climbs the first mound. All trips walk, curl, roll and uncurl. Lead only: one goal, no density or gap test on the hills.

Screens: desktop and phone for pillbug (hills, hillside) and tentacle; 11 folded pages loaded without page errors.

## 10:20 additions (owner 10:14 and 10:17)
- BOLT on phones (owner screenshot: arena a tiny square): `docs/bolt/course.css` phone block lets the page scroll and gives each board the full width at its own aspect; sub-page links become chips; scores stack; sound-map buttons share a row. `pin.js` floats the arena while the settings scroll.
- Palette lighter and less brown (`site.css` tokens: paper #faf6ee, ink #2f2822; dark mode neutral charcoal). Wood boards stay wood.
- Faint moiré behind every page with the bar (`site.js` `moire()`): two ring families in the level's wash at 7.5% opacity; one drifts with the scroll, so the interference slides. Static under reduced motion; off on app pages and in print.
