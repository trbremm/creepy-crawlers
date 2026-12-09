## 2026-12-09 10:25 — Prey fish: six sizes, sideways body wave


Owner (12-09 10:13): "Can the fishes have different sizes and lengths?"; 10:19: "the fish are using up and down movement instead of lateral".

Changes: walk/tentacle_toy/tfish.js: TF.SHAPES (n, scale) per pool slot: (8, .06) (5, .08) (12, .04) (6, .05) (10, .05) (8, .075); capsule, mass and struggle force scale with shape (makeSim). Sideways wave: the pond model runs in its own plane; world pose advances by the forward displacement U along the model's mean heading (EMA of head angle, TAU 0.5 s; head beat period ~0.32 s) and pitches by the mean heading's turn; sway dropped (lives in depth). Eye and danger rings see the world from the world pose. Drawing: shape3() gives [along, depth]; width scaled by depth, tail fin opens with |cos| of its yaw.

Checks (/tmp scripts, 3 mixes): speeds 0.11 (n5, n6) to 0.28 m/s (n8 big); climb 0.9 -> 1.22 m over 1.8 m (slow pitch); path z wobble 2.8 cm. Still arm (15 fish per shape, 30 s): no fear 15/15 hit every shape; fear gain 3: 2/15 (n8), 0/15 the rest; most turn back.
Games (fish/feedfish.mjs, water, 8 games, 120 s; fish/runs/lat_*): mixed + fear 3: 26.5, 21.75 (mean 24.1); same size + fear: 34.5, 34.75; mixed no fear: 38.25, 33.25. Eaten/in by slot (fear, mixed): n8 .06 0.95, n5 0.79, n12 .04 0.64, n6 0.90, n10 0.88, n8 .075 0.69.
Odd: same-size + fear now 34.6 vs 30.6 before the sideways change, though fear vs a still arm is stronger; not chased.
Next: unify the tentacle games (owner chose one game, one arm model; 3-D by default).
