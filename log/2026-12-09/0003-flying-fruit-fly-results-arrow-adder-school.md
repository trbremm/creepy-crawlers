## 2026-12-09 00:03 — Flying fruit fly: results (arrow adder school, board, densities, halteres, gusts)


Design and predictions: log/2026-12-08/2332. Code: `fly/sumcell.py` (school 1), `fly/fly.py` (board, world, eval), `fly/summary.py`,
`fly/export_js.py` (toy). All runs in the cloud container (CPU, 1 thread per process, 4 in parallel). Raw: `fly/results/sum_s*.json`,
`fly/results/fly_eval_*.json`, table in `fly/results/summary.json`.

**School 1, arrow adder** (`SEED=1..3 python fly/sumcell.py`, 3,000 steps, density 0.5-3x per batch, links averaged; ~2 min each).
RMSE (arrow length error) vs a + b one tick late, sum / difference through a half-turn seam, mean of 2 jitter draws:

| seed | ½x | 1x | 2x | 3x | ready (<= 0.06 at 1x-3x) |
|---|---|---|---|---|---|
| 1 | .162 / .153 | .031 / .031 | .045 / .056 | .052 / .049 | yes |
| 2 | .157 / .090 | .025 / .026 | .043 / .050 | .049 / .045 | yes |
| 3 | .188 / .161 | .045 / .045 | .057 / .060 | .066 / .057 | no (3x sum .066) |

Prediction 1 (<= .06 at 1x-3x in 3/3) holds in 2/3; ½x .09-.19 as predicted.

**Two fixes before the board flew (both found by the checks, not by learning):**
1. `walk/flight.py`'s hand controller (ka .9, kw .03) chatters: one unit of roll command spins the 1 mg body at ~7,000 rad/s against the
   flapping damping, so the haltere loop's time constant was ~0.2 ms, under the 0.5 ms physics step. It hovered in the 12-05 checks only
   because the wing amplitudes saturate. With a 1 ms brain tick it crashed 12-16 times per 10 s. New hinge gains: pitch KP .1, roll KR .022,
   haltere weight GH .04 (attitude loop ~20 ms, damping ~1); hand controller retuned to ka .05, kw .002 for the comparison.
2. The eye: a ring of single facets in the horizontal plane does not see a fruit 40 deg above it (the bearing eye then read ~0 and the
   fly ate 3-8 instead of ~20). Each eye column now pools a strip of facets out to 75 deg from the ring's plane (the fruit's direction
   projected onto the ring). Bearing eye tested alone on static blobs: right to the degree at all 12 bearings, 3 seeds.
3. (sign) the roll term of the hinge was first wired with the wrong sign; it flipped over at once. Fixed (dr = -KR steady_y).

**Fruit eaten per 20 s world** (10 worlds per row, world seeds 500-509: the same start and the same fruit sequence for every controller):

| controller | 1x | 2x | 3x | ½x | crashes |
|---|---|---|---|---|---|
| hand controller, perfect senses | 23.7 (22-25) | | | | 0 |
| board, exact adders, perfect eye (unit arrow) | 25.1 (22-29) | | | | 0 |
| board, exact adders, trained eye s1 / s2 / s3 | 20.4 / 20.4 / 19.6 | | | | 0 |
| board, trained adders + trained eye, seed 1 | 18.7 (16-24) | 18.8 | 19.1 | 12.2 (0-19) | 0 |
| seed 2 | 21.2 (18-25) | 18.3 | 19.6 | 6.0 (0-13) | 5 at ½x |
| seed 3 | 21.2 (18-25) | 18.4 | 17.3 | 8.8 (0-18) | 20 at ½x |

(Density m applies to the whole board: adders and both eye rings, own jitter draw per copy.)
- Prediction 2 (exact-adder board within 30% of the hand controller): yes; with a perfect eye it beats it (25.1 vs 23.7), with the trained
  eye 14-17% below. The trained eye's arrow is ~0.8 long instead of 1, so the fly cruises ~20% slower; that is most of the gap.
- Prediction 3 (trained adders >= 70% of the exact board, 3/3 at 1x): yes, 92-104%; 2x-3x 85-96%; ½x loses half or more and crashes in 2 of 3 seeds. As predicted.
- Prediction 4 (attitude oscillation): did not happen at 1x-3x (0 crashes in 90 worlds).

**Halteres off** (GH=0, 5 worlds): exact adders + perfect eye 16.0 fruit but 68 crashes; trained parts 2.0-5.6 fruit, 121-150 crashes
(3 seeds). The fast rate path is what keeps the fly upright, as in real flies without halteres.

**Gusts** (GUST=0.3: random pushes of 0.3 x body weight, new every 0.3 s on average; 5 worlds): hand 5.4 fruit, 8 crashes; trained
parts s1 / s2 / s3: 6.4 / 12.0 / 10.2 fruit, 11 / 1 / 6 crashes. Both struggle; the parts are no worse than the hand controller. Gusts
this strong are probably beyond a quasi-steady fly anyway (the hand controller drifts several cm per push).

**Toy** (`docs/fly/`): the trained parts run in the browser (sparse link lists from `fly/export_js.py`). Checked with Playwright against a
Python flight (seed 1, 1x): positions within 0.06 mm for 0.5 s, then the worlds draw different new fruit (separate random generators), so
paths part after the first fruit. No console errors.

**Shelf:** `library/parts/sum_avg_s{1,2,3}` (s1, s2 ready; s3 not, by .006 at 3x).

**Next (compounding schools, my picks):** a landing school (looming: slow down as the fruit fills the eye, the first new skill on top of
the adder board); a gust school for the wiring gains with the parts frozen (only the 8 scalars, ES), since gusts are the one place the
board is weak; then the walking bug's legs on the fly for take-off and landing.
