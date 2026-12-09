## 2026-12-09 13:35 — Floors and stairs drawn in true depth order (see-through Z fix)


Owner 12-09 13:29: "I noticed some issues with the seethrough, inconsistent Z levels".
Cause: floors and free ramps were sorted by one number, dep(centre) - 3·z, a guess (the true view depth weighs z by 1/tan(tilt) = 0.71, and centres say nothing for big or overlapping pieces). The see-through tests "covered by a later-drawn floor", so a wrong order showed as wrong fades and ghosts too.
Fix: docs/vivarium/draw.js VivDraw.order: every floor (chunkPiece: footprint, top, bottom) and ramp (rampPiece: footprint with its ends cut back off the floors it rests on, sloped top zAt) is a prism; pairs that overlap on screen get an edge: footprints overlapping -> the higher one there is nearer; separate -> in each screen column the one with smaller b is met first (holds for any heights); Kahn sort, plain view depth (b - z/TT) for ties and cycles. Used by docs/vivarium/index.html and the critters toy (island = one more prism; pieces before it go behind it).
Check (/tmp script, ray-cast against the same prisms, 12 worlds x 8 turns): pairs seen overlapping 695; wrong order old 13, new 1. (Ramp-as-slope model; with flat-prism ramps the old count was 40 of 860, and an earlier new version without slopes was worse, 197: ramps must be slopes.)
Caveat: chunks are modelled as straight prisms, their soil really tapers, so a stair just under a rim can still be judged covered.
