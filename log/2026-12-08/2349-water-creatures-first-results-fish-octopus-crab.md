## 2026-12-08 23:49 — Water creatures: first results (fish, octopus, crab, fin sup)

Design and predictions: LOG 2026-12-08 23:32. Code in `water/`. All runs in the cloud container (CPU, 1 thread per process).

**Fin cell, supervised stage** (`STAGE=sup SEED=1,2,3 python water/finschool.py`, 2,000 steps, averaged links, density 0.5-3x per batch, ~2 min each):
RMSE to the teacher (one tick late) at density ½x / 1x / 2x / 3x:
- s1: 0.177 / 0.027 / 0.038 / 0.028
- s2: 0.268 / 0.013 / 0.038 / 0.043
- s3: 0.139 / 0.018 / 0.031 / 0.035
Ready (bar RMSE <= 0.10 at 1x-3x) in 3/3, weak at ½x as every averaged cell. Prediction 1 held.

**Octopus, hand check** (`water.py` octopus body, hand sine): arms of 6 pieces with one tick of lag per piece give 0.4-0.5 m/s, with two
ticks per piece 1.0-1.6 m/s (spread 0.3-0.9 rad, amplitude 0.4-0.7). So arm piece k reads the wave chain's slice 2k (a composition choice, no new part).
Left arms through a mirror join (wave flipped, steer kept): symmetric beat, no drift (y stays 0.0), steer bias turns it.

**Food per minute, hand glue muscles** (3 worlds per mix, `python water/fish.py 3 3`, `python water/octopus.py 3 3`):
- fish: mix 1 / 2 / 3 = 30.0 / 32.7 / 29.0; hand twin (hand wave + argmax seek) 16.3.
- octopus: 14.0 / 14.3 / 13.7; hand twin 10.0.
The hand twin's seek (steer to the brightest column) is crude; the shelf eye + steer parts beat it, so it is not a strong bar.

**Crab** (`python water/crab.py 10`, 3 all-library mixes x 10 worlds; legs leg_s2/s3, twist angle_s2/s3, eye seed i, cord relay_avg_s3):
- eats only at its claw tips (0.6 m, claws aimed by the eye arrow through a twist join): 8.5 / 5.3 / 6.2 food per minute;
- control, eating with the bug's rule (within 1.5 m of the head, `EATHEAD=1`): 10.1 / 9.1 / 10.3.
The claws cost 1.6-3.8 food per minute: the arrow points them right, but a claw tip is a smaller mouth than the bug's 1.5 m circle.
Mix 2 (legs alternating s3, s2) is weakest with claws (min 1, max 9 over worlds).
Prediction 4 (crab walks at the bug's speed, no new part) held in the sense that nothing new was trained; its food is below the library bug's 12.9-15.6 (other eyes, other arena runs, not a matched comparison).

**Browser** (`docs/water/`, built by `python water/build_page.py`): fish, octopus and crab live; `node water/web/water_test.js` against
Python references (`python water/export_js.py`, 600 ticks): brain alone, max bend difference 7e-6 (fish hand), 4e-5 (fish fin), 1.3e-5 (octopus),
crab leg commands 8e-6. Closed loop: crab 1.5e-5 m, octopus 1.2e-3 m, fish fin 0.06 m, fish hand 0.25 m after 12 s (float32 against float64 drift in
a turning swimmer; brain-alone agreement shows the parts match). Bug found on the way: fish.py scaled fin output by 0.4 instead of the fin school's 0.4/0.75 (fixed).

**ES stage restarted:** first launched with σ 0.02, lr 0.01; stopped at generation 20 (logs `water/logs/fin_es_s*_sigma02_stopped.log`;
centre on the check set 4.0-4.6 m/s, no trend) after reading `SCHOOLS.md` (merged from main): σ 0.02 broke the tentacle bend cell. Restarted with the careful
recipe: σ 0.005, Adam lr 0.002, 12 antithetic pairs, keep best on a fixed check set (courses 11-13 at 1x), 100 generations, density drawn per generation.

Next: ES results; food per minute in the pond at ½x-3x (`water/density_day.py`); 10-world runs per fin seed; site and PR.
