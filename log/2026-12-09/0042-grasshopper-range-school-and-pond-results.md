## 2026-12-09 00:42 — Grasshopper: range school and pond results


Follows the design entry log/2026-12-09/0016. Code: `hopper/peer.py` (peering chain), `hopper/range_school.py` (the school),
`hopper/hopper.py` (pond world + board, `eval`, `record`), `hopper/summary.py`. Toy: `docs/hopper/`. Results files: `hopper/results/`.

### What had to change before anything learned (probes, all on the frozen shelf parts)
- **Through the shelf relay and adder the parallax drowned.** Eye arrow y is small (0.01-0.15); the relay's own error is ~0.1 and it
  chatters at period 2; the best 1-D map from the chain's output to distance was at chance (median error 1.9 m, 3 eye seeds), against
  0.25-0.6 m for an exact delay and subtraction. Code change: a wiring gain **GY = 8** on the eye's y before the delay line (`peer.py`).
- **A bearing offset broke it.** The relay's gain is 1.45 at this frequency, so any steady bearing (leaf not dead ahead) leaves a DC
  term in "now - delayed" that swamps the parallax: 0.05 rad was enough. The board turns to face the leaf first (|bearing| < 0.06 rad).
- **The sign flips every half sway.** A **sway-locked half-turn seam** (switched by the sway motor's phase, `seam_sign`, lag measured
  as -2 brain ticks) rectifies the parallax, so the range cell sees a positive pulsing signal. An operation, no part.
- With GY 8, ±2-tick averaging and offset 0.1 rad, the best 1-D map is 0.24-0.41 m median (p90 0.56-1.3 m), 3 eye seeds.

### Range school (all at 1 thread, ~2.5 min per seed for 3,000 steps)
| Round | Change | s1 (eye 1) | s2 (eye 2) | s3 (eye 3) | s4 (eye 2) |
|---|---|---|---|---|---|
| v1, 3,000 steps, upstream 1x/2x | - | up1 0.37-0.44 m, up2 0.68-0.80 | stuck (constant) | up1 0.49-0.65 | - |
| v2, 8,000 steps, batch 64, upstream 1x/2x/3x | | up1 0.34-0.47, up2 0.62-0.73 | stuck | up1 0.52-0.60, up2 0.61-0.68 | up1 0.84-0.93 |
| **v3**, + eye settled 20-200 ticks before the sway, loss from tick 37 | | **up1 0.32-0.42 (p90 0.76-0.90), up2 0.42-0.45 (1.15-1.23)**, up3 0.67-0.71 (1.54-1.80) | stuck | up1 0.48-0.52 (1.00-1.08), up2 0.67-0.74 (1.50-1.58) | up1 0.64-0.84, up2 0.86-0.94 |
(median |range error| of the mean of the last 6 ticks, 1,024 fresh scenes per cell, range cell at 1x-3x; ½x everywhere 0.9-3.7 m.)
The v3 change mattered in the board: v1 seed 1 read 0.3-1 m short there, because in the school the eye started from rest at the start
of the sway while in the board it has settled on the leaf while turning (checked: same part, same scene, pre-run 0 vs 200 eye ticks:
3.22 vs 2.90 m at 4 m, 8.33 vs 7.27 m at 8 m).
**None meets my bar at every density** (median ≤ 0.6 m and p90 ≤ 1.5 m at 1x-3x upstream). Seed 1 meets it at 1x-2x. Seed 2 is a bad
start in all three rounds (eye seed 2 is not the reason: seed 4 on the same eye learns, weakly).

### Pond (10 worlds × 90 s per row, the same 10 worlds for every arm; `ARMS=... python hopper/hopper.py eval`)
First round (islands 2 m, neighbours ≤ 10.5 m, leaf ≤ 1.2 m from the centre; `results/pond_round1/`): the hand arm splashed 27% of
jumps (lateral aim error from the real eye when facing, leaves near the edge) and 9 of the parts' jumps were beyond the schooled 10 m
(errors 1.8 m there, 0.2-0.5 m inside). Changed the world: neighbours ≤ 9 m, leaf ≤ 0.8 m from the centre. Final:

| Arm | Density | Leaves / 90 s (sd) | Jumps | Splash per jump | |range error| median (p90) |
|---|---|---|---|---|---|
| hand (true distance, exact charge) | - | 10.0 (0.8) | 100 | 0.07 | 0 |
| parts, range s1 / s3 / s4 | 1x | **9.6 / 10.5 / 10.1** | 96 / 98 / 102 | 0.18 / 0.19 / 0.06 | 0.21 / 0.38 / 0.71 m (0.74 / 0.81 / 1.14) |
| parts | 2x | 6.4 / 5.4 / 3.5 | 84 / 83 / 82 | 0.37 / 0.61 / 0.65 | 0.86 / 1.26 / 1.49 |
| parts | 3x | 6.6 / 8.5 / 4.6 | 84 / 92 / 84 | 0.33 / 0.25 / 0.57 | 0.82 / 0.77 / 0.86 |
| parts | ½x | 2.2 / 1.2 / 1.5 | 72 / 75 / 71 | 0.69 / 0.79 / 0.79 | 1.65 / 2.46 / 2.48 |
| no peering (always 6 m) | - | 7.0 (2.9) | 128 | 0.72 | - |
| walker (never jumps) | - | 0 | 0 | - | - |
(`results/pond_eval_base.json`, `pond_eval_v3_k{1,3,4}.json`, `pond_summary.json`.) Density = every trained part of the peering and
charging chain at once (eye, relay, both adders, range cell); the walking parts stay at 1x.

**Against the predictions** (0016): 1. range school 2 of 3 meet the bar - **wrong**: 0 of 4 at every density; 1 of 4 at 1x-2x, 2 of 4
at 1x. 2. parts ≥ 70% of the hand arm's leaves with ≤ 25% splashes - **right at 1x** (96-105%, 6-19%), **wrong at 2x-3x** (35-85%,
25-65%). No-peering splashes ≥ 40% - right (72%), but it eats 70% of the hand arm because it skips 3.6 s of peering per jump and retries
fast. Walker ≤ 20% - right (0; leaves on its own island were rare after the world change). 3. ½x fails - right.

**Odd:** 2x is worse than 3x for range seeds 1 and 3 in the pond (not in the school). The charge adder's error is multiplied by 1/0.4
(the wiring gain into it), so at 2x-3x (adder RMSE .04-.07) it alone adds ±0.5 m; I did not split the loss between range and charge.

**Next:** (a) split the 2x-3x loss (exact charge adder with parts range, and the reverse); (b) a "decide" school for walk-or-jump and
when to stop peering (now a hand sequencer); (c) a landing/righting school; (d) a live JS port of the toy (it replays Python runs now).

### Addendum: where the 2x-3x loss is (next step (a), run right away)
`EXACT_CHARGE=1` (the charge comparison exact, the range chain still parts), 10 worlds per row:
range s1 at 1x / 2x / 3x: 9.4 / 6.3 / 6.5 leaves, splash 0.14 / 0.39 / 0.31, range error 0.24 / 0.99 / 0.76 m;
range s3: 10.5 / 5.3 / 8.8, splash 0.19 / 0.63 / 0.20, range error 0.36 / 1.30 / 0.68 m.
Same as with the trained charge adder, so **the loss at 2x-3x is in the peering chain** (eye, delay, adder, range at that density), not in
the catapult's adder. The school tested the range cell on upstream data from a few jitter draws; the board draws a new one per world.
