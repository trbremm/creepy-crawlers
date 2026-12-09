## 2026-12-09 01:33 — Fruit fly gust school v1: fails on fresh worlds; v2 started


Design: log/2026-12-09 00:20 (school 3). Code `fly/gainschool.py` (v1 = default VER). Run: `SEED=1 PROCS=3 python fly/gainschool.py`
(30 iterations, 8 antithetic pairs, sigma 0.1 on log-gains, lr 0.05, step divided by the spread of the pair differences; score =
fruit - 2 x crashes per 10 s world, 4 training worlds 900+ per iteration, GUST 0.3; stand-in board = exact adders + perfect eye). 30 min.
Result `fly/results/gains_s1.json`, log `gains_s1.log`.

The centre score wandered between -6.25 and +9.75 with no trend (each iteration draws new worlds). Final gains vs start: GE .37->.30,
GF 1.2->2.44, GH .04->.098, KP .1->.15, KR .022->.023, GZ .5->.14, GV .6->.14, KZ .6->2.3, GY .5->3.2, GR .02->.075, KY 1->1.38.

**Fresh test, GUST 0.3, world seeds 500-509, 20 s, trained parts (fruit, crashes in 10 worlds):**

| brain | old gains | school-3 v1 gains |
|---|---|---|
| hand controller | 5.7, 25 | |
| stand-in (exact adders, perfect eye) | 11.8, 22 | 7.6, 33 |
| trained parts s1 | 6.4, 44 | 4.8, 9 |
| s2 | 11.3, 6 | 6.7, 22 |
| s3 | 9.9, 18 | 6.4, 14 |

**Failure.** The v1 gains are worse even on the stand-in board they were schooled on (fewer fruit, more crashes). Fruit drops in 3/3
seeds; crashes fall in 2/3 and rise in 1/3. Prediction ("crashes fall by half, fruit up") wrong. Why, as far as I can see: the score is
very noisy (4 short worlds), and dividing the step by the spread of the score differences makes the step full-size even when the
differences are pure noise, so the gains random-walked (GY grew 6x, which also drives the turn adder far beyond the 0.5 arrows it was
schooled on). Not adopted. (Calm-air check of these gains: `fly_eval_calm_new.json`, reported in the next entry.)

**v2 started** (`VER=_v2 NW=8 SECS=20 ITERS=21 PROCS=3`): plain finite-difference steps (no normalisation), 8 worlds x 20 s per score,
gains kept within 1/3x-3x of the start, the centre validated every 3 iterations on fixed worlds 950-957, the best-validated gains kept
(the start gains too, if nothing beats them).
