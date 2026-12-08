## 2026-12-09 00:37 — Water creatures: fin ES, final pond runs, density

Follows LOG 2026-12-08 23:32 (design, predictions) and 23:49 (first results).

**Fin ES** (`STAGE=es SEED=1,2,3 python water/finschool.py`; careful recipe: σ 0.005, Adam lr 0.002, 12 antithetic pairs, 100 generations,
2 courses × 400 ticks per candidate, density drawn per generation from ½x-3x, keep best on courses 11-13 at 1x; ~31 min per seed).
Course speed (m/s along a turning target heading) on fresh courses 901-903 at density ½x / 1x / 2x / 3x (`water/results/fin_es_s*.json`, `fin_course_tests.json`):
- hand glue: 3.29 / 4.13 / 3.88 / 3.76
- sup s1 / s2 / s3: 3.20 / 4.07 / 3.61 / 3.69; 3.72 / 4.25 / 3.60 / 3.63; 3.23 / 4.34 / 3.80 / 3.73
- **ES s1 / s2 / s3: 4.06 / 4.56 / 4.44 / 4.49; 3.91 / 4.51 / 4.36 / 4.40; 3.71 / 4.53 / 4.26 / 4.22**
ES beats its own start in 3/3 at every density (+5 to +23%) and the hand glue by 9-19% at 1x-3x, 13-23% at ½x. All 3 meet the bar
(≥ 0.9 × hand at 1x-3x): **ready 3/3**, shelved as `fin_es_s1..3`. Prediction 2 held (5-20% over sup in ≥ 2/3; it was 3/3).
The check-set score during training wandered 4.38-4.57 with no clear trend, so most of the gain came early (keep-best picks it).

**Pond, 3 eye mixes × 10 worlds (world seeds 1000-1009), food per minute** (`water/results/fish_day_*.json`, `octo_day_*.json`):
- fish, hand glue: 29.4 / 30.9 / 31.8; ES fin s1: 31.4 / 32.5 / 31.2; s2: 30.3 / 32.1 / 30.7; s3: 29.3 / 31.7 / 30.4; hand twin 14.6.
- octopus, hand glue: 11.9 / 12.1 / 11.5; ES fin s1: 12.9 / 13.1 / 12.6; s2: 12.7 / 13.2 / 13.0; s3: 12.6 / 13.0 / 12.7; hand twin 10.8.
- The fins swim 5-10% farther per day (fish 416-463 m vs 399-420; octopus 193-211 vs 173-183) but eat about the same: food finding is
  limited by the eye and steer, not by speed. Octopus +0.7 to +1.4 food per minute in all 9 (fin, mix) pairs; fish within ±2.
- Prediction 3 held: the octopus swims and steers, slower than the fish (about half the distance).

**Density in the pond** (`water/density_day.py`, 3 mixes × 4 worlds = 12 per cell; world seeds 2000-2003; averaged parts at m, clock and eye at 1x):
- fish hand: 18.6 / 26.8 / 23.5 / 21.9 at ½x / 1x / 2x / 3x
- fish sup fins: 15.2 / 23.1-24.6 / 15.6-18.1 / 17.0-17.9 (3 seeds)
- fish ES fins: 15.3-16.6 / 26.9-28.6 / 22.9-25.0 / 22.9-25.7 (3 seeds)
- octopus hand: 7.3 / 9.2 / 8.5 / 9.0; octopus ES fin s1: 5.8 / 9.9 / 7.6 / 8.9 (one fin seed only)
The ES fins fixed the supervised fins' loss at 2x-3x (17 → 23-26, hand 22-24). At ½x every creature loses a third to a half, hand glue too:
the shelf's averaged wave and cord are weak there (known). The octopus density row rests on one fin seed.

**Browser:** `docs/water/` rebuilt with the ES fins (default fin_es_s2) and drawn with the shared pyrography kit (`docs/style/pyro.js`, merged from main, PR 56).
Parity after the rebuild: brain alone max bend difference 4.3e-5 (fish, fin_es_s3), 7e-6 (fish hand), 1.3e-5 (octopus); crab 8e-6. Closed loop drift
0.25-0.39 m for the fish over 12 s (float32 vs float64 in a turning swimmer), 1e-3 m octopus, 1.5e-5 m crab.

**What failed or is weak:**
- The crab's claws: 5.3-8.5 food per minute against 9.1-10.3 with the bug's mouth (10 worlds per mix). The aim works; the reach is small.
- The crab is the bug's body drawn differently: its feet push from the bug's places, so its turning is the bug's. A real crab leg layout would need its own leg school.
- The hand twin is weak (crude seek), so "beats the hand twin" says little; the fair comparison is hand glue vs fin with the same eye.

Next (own pick): a claw-reach school (a cell that extends the claw by the eye's distance cue) so the crab stops losing food to its claws; or a crab leg layout.
