## 2026-12-09 11:51 — Food smell per floor vs the stair-foot window; see-through floors


Owner asked (12-09): should food give off a smell? Then "do it" to: a smell field per floor that spreads and fades, joined along stairs/bridges, with wind; two antennae (log left minus log right, Weber) into the shelf steering (added to the eye ring like a seen target); test against the stair-foot "window" lure and drop the lure if smell does as well.
Also (owner via coordinator): "we need to be able to see through barriers in the new floating islands toy".

## Code
- docs/vivarium/smell.js (new): per-floor grid (1 m cells, walkable mask), diffusion D=0.2/tick, decay D/L² (L=12 m), upwind wind from two slow crossing waves, 1-D chains along links coupled to the floor cells at both ends. at(walker) reads floor, link or 0 while falling.
- docs/vivarium/vivland.js: options smell, smellG (antenna gain), smellW (weight on the eye ring), smellL, antA/antL (antenna angle 0.5 rad, length 1.2 m).
- docs/vivarium/index.html: smell on with window kept (best arm below); ?nosmell, ?nowindow to switch off. See-through: hidden bugs redrawn at alpha 0.32 over chunks that cover them (pixel alpha test on baked chunk canvases).
- walk/web/page.html (critters): floors covering the watched bug fade to alpha 0.3; other hidden bugs and bugs behind the island are drawn as faint ghosts. Smell NOT yet in the critters toy.

## Runs (node docs/vivarium/run_node.js ISLAND 2 none drop=1 ..., 24 bugs, 2 seasons; food per bug)
Dev islands 1-4 (8 seasons): plain 6.22 (11.9 crossings) | window 6.93 (41.5) | smell G5 6.72 (16.4) | G15 6.99 (15.5) | G15 W1 7.11 (17.2) | G5 L20 7.10 (15.1). G15 W1 beat window in 5/8 seasons.
Fresh islands 5-8 (8 seasons, results/smell2): plain 7.55 (14.4) | window 7.55 (37.6) | smell G15 W1 7.48 (16.6) | smell + window 7.91 (41.6, beats plain in 5/8).

## Reading
- Smell does as well as the window on food (16 seasons pooled: 7.30 vs 7.24) but brings far fewer crossings (~16 vs ~40): it pulls bugs within a floor, rarely up a stair. On fresh islands neither smell nor window beats doing nothing (7.48 / 7.55 / 7.55): the +11% for the window on dev islands did not hold.
- Smell + window is the best arm on fresh islands (+5%, 5/8 seasons), weak. Kept both on the vivarium page; did not drop the window, because smell alone does not get bugs across floors.
- Next: make the smell strong enough along links to replace the window (lower decay on chains, or a gradient read at the foot), and put smell into the critters toy for the 16-world test.
