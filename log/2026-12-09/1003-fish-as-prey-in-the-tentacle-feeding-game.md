## 2026-12-09 10:03 — Fish as prey in the tentacle feeding game


Owner (12-09 09:52, via the coordinator, "Yes" to: put the aquarium's fish into the tentacle feeding game as prey, ideally afraid of the arms).

Design (shelf parts only, no training):
- walk/tentacle_toy/tfish.js: pond fish (water/web/water.js: shelf clock wave_invert, wave_body_avg_s2 chain, fin_es_s<mix> per joint, eye ring bearing_s<mix>/steer_s<mix>, relay_avg_s3 cord) scaled 1 fish m = 0.06 m (15 cm fish). Eye ring looks at a lure 8 fish-m ahead towards the far side (hand-written goal).
- Fear = libbug DangerSeer (terrain danger eye): 2nd bearing ring on arm joints + floor/roof points within 10 fish-m (0.6 m) -> half-turn seam -> adder seed 1 -> steer. Gain 3 on the page.
- makeSim (docs/tentacle/index.html): opts.fish -> 6 capsule bodies; free fish are driven kinematically (qvel to the fish model's pose each tick); a touched fish is synced from the physics and swims as a force (gain 2 N/(m/s), at most 0.5 N); free again 1 s after its last touch (counted as escaped). Fish are exempt from lost/faded; passed if they leave |x| > 2.
- Page: Prey row (fish that flee = default, fish, objects), fish drawn in the pyro style, medium default now water. docs/tentacle/fishkit.js built by walk/tentacle_toy/build_fishkit.py.

Predictions: fish eaten about as often as objects; fear lowers catches by a quarter or more.

Results (walk/tentacle_toy/fish/feedfish.mjs, page code, 16 seg hand brain, squishy, one mouth, 120 s games, 2 seeds x 4 games = 8 per line; raw in fish/runs/):
| prey | air eaten | water eaten | touched | escaped |
|---|---|---|---|---|
| objects | 36.3 | 24.5 | | (lost 4.8-7) |
| fish, no fear | 31.5 | 35.9 | 44-55 | 15-17.5 |
| flee gain 1.5 | 30.9 | 30.3 | 44-57 | 16.5-22 |
| flee gain 3 | | 30.6 | 52 | 20.5 |
| flee gain 6 | | 25.5 | 45 | 19.5 |
Fish force 0.25 / 1 N (gain 1.5, 4 games): 29.8 / 28.5 vs 33.5 at 0.5 N: no clear effect.
Still-arm test (/tmp script, vertical arm at x=0, 15 fish across 3 mixes x 5 heights): fish hitting the arm 15/15 (gain 0), 5/15 (1.5), 1/15 (3), 3/15 (6). Free fish speed 0.24 m/s.

Verdict: prediction 1 held (fish ~ objects, more in water); prediction 2 failed: fear costs the hunting arm only ~15% (36 -> 31) at gain 1.5-3, because the arm reaches faster than the fish swims. Next idea if wanted: a flight burst (faster clock when afraid) or a fish school.
