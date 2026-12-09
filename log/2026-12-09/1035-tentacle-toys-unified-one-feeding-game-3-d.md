## 2026-12-09 10:35 — Tentacle toys unified: one feeding game, 3-D default


Owner (12-09 10:18): "the tentacle toys are diverging. Unify them"; chose "One game, one arm model" (decision card, 10:22); 10:23 "And have it 3D by default".

Changes (docs/tentacle/index.html, copied to walk/tentacle_toy/web/):
- makeHoles gains prey fish (opts.fish, same code as makeSim: capsule per slot, free fish driven by qvel, struggling force, escape after 1 s, fear sees all arms' joints).
- Game row: Feeding (= arms from holes, default), Feel then grab (lesson), Touch school (lesson). The old one-arm roof game is no longer offered (makeSim/makeSim3 kept for Node checks; its UI hidden).
- New rows in the game: View (3-D drag to turn, default | side view), Prey (moved), Brain (learned cells | hand-written, per game), Stream (moved).
- drawHoles3: back wall with holes at y = 0.16, arms in the plane y = 0, floor web, fish via fishInk3 with their sideways wave in depth; own projection scale (SC3 185, CY 450).
- Side view: fish drawn in drawHoles too.

Predictions: learned arms beat hand-written ones; 4 arms near the spawn cap.
Results (walk/tentacle_toy/fish/holesfish.mjs, page defaults: stretched cell, drum 2.5, wrap, solid, tip 40, gain 3; 2 seeds x 4 games x 120 s; fish/runs/holes/):
| arms | brain | fleeing fish | objects |
|---|---|---|---|
| 1 | learned | 35.0 (35, 35) | 48.9 (48, 49.75) |
| 1 | hand | 18.8 (13, 24.5) | 23.3 (25, 21.5) |
| 4 | learned | 58.9 | 58.6 |
| 4 | hand | 55.6 | 50.3 |
Spawn cap is 60 per 2 min (one per 2 s, 3 at once), so 4 arms saturate. Fish escape < 1 per game here vs ~20 from the old roof arm (strong tip suckers + wrap).
Both predictions held. Next: a harder stream (more prey or faster fish) so more arms can be compared.
