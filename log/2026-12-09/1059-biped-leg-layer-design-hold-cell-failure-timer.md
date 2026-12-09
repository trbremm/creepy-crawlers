## 2026-12-09 10:59 — Biped leg layer: design, hold-cell failure, timer school predictions


Owner (12-09 09:54): "move on with the biped with more stratified localized integrated parts ... a multiscale integration". Plan (thread reply):
joint layer (2 ms, shared reflex cell per joint) < leg layer (stance/swing unit per leg, its own clock, ticks every 10 ms) < body layer
(balance and foot placement, today's adders) < goal layer (speed, mark). Each layer talks only to its neighbours. Start with the leg layer,
because it retires the last hand rule (the global leg-swap timer).

**Probe 1, Cruse-style local rules with no timer** (`SWITCH=local`, `brain.LocalLegs`: swing -> stance when my foot lands DA ahead of the
other; stance -> swing when the other took the load ahead of me; knee folds until the thigh is near its target). Walk gains s3_r2,
6 thresholds (DA 0/.1/.2 x DQ .1/.2), exact and part adders, commands 0/.4/.8, worlds 901-902: **falls in 1.1-2 s in nearly every run**
(backward, speed -0.4 to -0.5; 4 of 72 runs last 10 s). A dynamic biped needs the step's timing; position rules alone do not give it.

**Probe 2, the same timer as the hand rule but owned by each leg** (`SWITCH=clock CLOCK=hand`, `brain.ClockLegs`): each leg has a swing
clock hm = max(m, .97 hm), set when it lifts, ticked every 10 ms (a slower layer); swing -> stance on touch once the clock < C_MIN = .40
(0.30 s), or at C_MAX = .14 (0.64 s); stance -> swing when the neighbour becomes stance; knee folds while clock > .32. Same 12 runs:
**all up 10 s**, steps 0.47-0.49 s, speeds as with the hand rule (e.g. 0.46/0.53 at 0.8). So the hand rule can be written as two local units.
(First try had a bug: the new swing leg read its old, faded clock before its next tick and swapped straight back; fixed.)

**Probe 3, the shelf HOLD cell as that clock** (`CLOCK=part`, `hold_d97_avg_s2`, mirror pair): **fails** (falls in 3-8 s, steps 0.05 s).
Pulse test (seeds 1-3): a one-tick pulse peaks at only 0.11-0.26; an 8-tick pulse reaches 0.72-0.90 but halves in ~5 ticks, gone by 50.
The hold cell learned the antennae's touch statistics, not a 0.97/tick leak. A real gap on the shelf: no slow cell.

**School: the swing timer** (`biped/timer_school.py`): cell [F, P, P], input (flag, 0) held while swinging, output y = 1 - 0.985^n
(n leg ticks since the flag came on), 0 while off; averaged links, 0.5-3x; 2,500 steps, 160-tick sequences, 3 seeds.
Thresholds then: 0.30 / 0.37 / 0.64 s = y .36 / .43 / .62.
**Predictions:** a slow integrator is hard for these cells (the hold failed); I expect 1-2 of 3 seeds under the 0.06 bar at 1x-3x, crossing
times within ±5 ticks of 30 / 37 / 64 at 1x; ½x fails. In the walker (CLOCK=timer), ≥ 90% up in fresh worlds where the timer passes its bar.
If no seed learns, next is the shape answer: a relay chain as a delay line (the time is where the front has got to).

## Results (added later the same session)

**Timer school: failed 0 of 3** (`SEED=1,2,3 python biped/timer_school.py`, 2,500 steps, 2.5 min each). RMSE .126-.130 at 1x-3x
(bar .06), never crosses y = .36 at any density: the cells give a small flat output. As feared, a 30-60-tick ramp is beyond [F, P, P] cells
with this recipe. Parts saved as `timer_avg_s{1,2,3}` with ready = false. Prediction (1-2 of 3): wrong, 0 of 3.

**Shape answer: the relay chain as each leg's clock** (`CLOCK=delay`, `brain.DelayClock`): `relay_avg_s3`, 34 slices, ticked every
20 ms (every 2nd leg tick); the swing flag is held at its head; time since lift = consecutive slices from the head with x > 0.5, x 20 ms
(read like a ruler; returned as .97^t so the exact clock's thresholds apply). Pulse check at 1x: .89 / .65 / .45 / .31 / .21 at 4 / 16 /
28 / 40 / 52 ticks against .97^t = .89 / .61 / .43 / .30 / .21. Density follows the adders (env M set by `run.episode`).
- Threshold grid (worlds 911-912, not the test worlds; gains s3_r2, adder s1 1x; commands 0/.4/.8): C_MIN .36-.50 changes nothing;
  C_LIFT (knee straightens) .38 gives up 1.0, speed error .10 (hand rule on the same worlds: 1.0, .10); .28-.32: .44-.61; >= .55 falls.
  C_LIFT = .38 adopted.
- Fresh worlds (`SWITCH=clock CLOCK=delay JOB=walk NWORLD=2 TAG=_legs python biped/evaluate.py`, gains s1_r2 and s3_r2;
  `results/eval_walk_legs.json`), against the hand timer (`eval_walk_pin2.json`), shelf adders s1-s3:

| gains | timer | up ½x / 1x / 2x / 3x | mark miss (median) 1x / 2x / 3x | speed at 0 / .4 / .8, 1x |
|---|---|---|---|---|
| s3 | hand (one body timer) | .17 / 1.00 / .95 / 1.00 | .25 / .39 / .38 | .03 / .33 / .46 |
| s3 | **leg layer (relay clocks)** | .19 / .98 / .95 / .98 | **.11** / .44 / .74 | .03 / .30 / .45 |
| s1 | hand | .17 / 1.00 / 1.00 / .95 | .31 / .79 / .42 | .02 / .25 / .50 |
| s1 | leg layer | .12 / .98 / .98 / 1.00 | .52 / .62 / .46 | -.21 / .02 / .13 |

(42 runs per cell.) With the gains the threshold was set for (s3), the leg layer matches the hand timer; with s1's gains it stays up but
walks slower than told. Adder s3 at 2x still drifts backward in both. **The hand timer is retired; the leg units' comparisons (touch and
clock below a threshold; tell the neighbour) are still hand logic.**

**Toy:** new run "legs own clocks" (walking to the mark with the leg layer). Page section `docs/biped/#layers`.
**Next:** joint layer (one shared reflex cell for all six joints, mirrored); retune the body gains with the leg layer in the loop
(a gain school with CLOCK=delay); the leg unit's comparisons as a trained cell (inputs: touch, own clock, neighbour's state).
