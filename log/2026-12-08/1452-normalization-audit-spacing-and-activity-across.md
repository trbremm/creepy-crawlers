## 2026-12-08 14:52 — Normalization audit: spacing and activity across the shelf (design and predictions)


Owner (12-08 14:50, project chat): "are we 'normalizing' the volumes?" Audit of every part family on the shelf for two kinds of normalization,
read from the code; then a density sweep on two shelf parts. The touch-skin spacing fix (drum mode, links weighted by real length) is being
tested in another thread and is not repeated here.

**Code read (no runs).** What each family does:

| Family (files) | Spacing: what a link depends on | Activity: how a point adds up what it hears |
|---|---|---|
| Ribbon / field-port parts: wave, relay, seek, leg, angle, nangle, mult, antenna (`library/port.py` Strip, `bug/vol.py` Ribbon, `ribbon/wave2.py`, `board.py`) and the vision bearing/steer modules (vol.Ribbon) | real distance between points (4 bands, cut at 1.6); but a slice is always 1 unit long and always 16 points, so "real" = "per slice" in use | plain **sum** over every neighbour within reach, no division. Read-outs are normalised: arrow = (2/K) Σ, eye ring arrow = (2/N) Σ |
| Trees (`ribbon/tree/treevol.py`, `twisttree.py`) | real distance in the node's plane (hyperbolic or flat) | plain sum. The hyperbolic layout keeps every node's surroundings the same at any depth, which is degree normalization done by geometry; flat trees crowd (more neighbours deep down) and fail (finding 6) |
| Sphere (`spherevol.py`) | geodesic distance; points at fixed spacing 0.5 | plain sum (trained). The hand-made shape check (`sphere_screen.py`) divides by degree |
| Turing-machine tick / tape / head (`tm/`) | ribbon rule, real distance, fixed slice | plain sum |
| Tentacle cells (`walk/tentfield.py`, `tentport.py`, `tenttouch.py`) | **per hop**: one message from the cell above, one from below; own segment length is an input (sl / 0.2 m), the port itself is in metres | messages are separate inputs (concatenated), not summed: every cell has exactly 2 slots, so no loudness problem; ends get zeros |
| Touch skin (`walk/tentskin.py`) | per hop (the known problem; fix in the other thread) | as the tentacle cells |

So: nothing in the trained volumes divides by neighbour count. It has not hurt so far because every part is only ever grown in **length**
(more slices, bigger rings, deeper hyperbolic trees), never in **density** (more points per unit volume): the interior of a longer chain
hears exactly what the interior of the trained chain heard. Where density did change, it failed: flat trees (crowding), the touch skin at
other spacings.

**Test design.** `library/density.py` (new): take a shelf part and build the same strip at a different point density, without retraining:
every point is replaced by m copies jittered by sigma 0.05 (m = 2, 3), or a random half of the points is kept (m = 0.5). Every copy keeps the
part's own base drive and self term; field slices are densified the same way; arrows are read with (2 / points in the slice). Two arms:
- **raw**: links summed as trained (a denser volume is louder by about m);
- **norm**: every link divided by m (a mean over neighbours, the density-aware rule; at m = 1 it is the trained rule).
Parts: `relay_s1..3` (chain; followed share at 24 slices and RMSE) and `seek_v3_s1..3` (cell; RMSE to its teacher). 3 seeds each, 2 jitter
draws per setting. CPU, cloud container.

**Predictions.**
1. m = 1 reproduces the shelf scores (sanity).
2. raw: both parts break at m = 2 and 3 (the relay stops following: RMSE > 0.25 at most slices; seek RMSE > 0.2) and at m = 0.5 (too quiet:
   signals die out along the relay).
3. norm: much closer to the shelf numbers at every m, but not exact at m = 2, 3, because copies of one point hear each other at distance ~0
   (a self-link the trained part never had). I expect relay still to follow at m = 2 in at least 2 of 3 seeds.
