## 2026-12-09 01:54 — Fruit fly gust school v2 stopped, v3 grid: the hand-set gains are already best


Follows the gust v1 entry earlier today.

- **v1 gains in calm air** (`fly_eval_calm_new.json`, trained parts, worlds 500-509): 10.6 / 11.8 / 11.8 fruit (old gains 18.7 / 21.2 /
  21.2), 0 crashes. So the v1 gains also halve the fruit in calm air. Confirms: not adopted.
- **v2 ES** (`VER=_v2`, plain steps, 8 worlds x 20 s): stopped by a restart of the cloud machine after 5 of 21 iterations. Its centre
  scores swung from -43 to +2 between world sets (`gains_v2_s1.log`): even 8 gusty 20 s worlds are too noisy for ES on 11 gains here.
- **v3 grid** (`python fly/gaingrid.py`, resumable): only GH (halteres) and GF (optic flow), each x 0.5 / 0.75 / 1 / 1.5 / 2, every cell
  on the same 16 worlds (900-915, 20 s, GUST 0.3), stand-in board (exact adders, perfect eye); score fruit - 2 x crashes. 400 worlds, 6 min.

| GH \ GF | x0.5 | x0.75 | x1 | x1.5 | x2 |
|---|---|---|---|---|---|
| x0.5 | -2.50 | -3.50 | -6.12 | -18.81 | -33.31 |
| x0.75 | -1.94 | 0.81 | -0.75 | -7.06 | -17.69 |
| **x1** | -5.62 | 0.62 | **4.75** | -1.31 | -19.62 |
| x1.5 | -8.75 | 2.44 | 3.00 | -1.88 | -9.88 |
| x2 | -11.19 | -0.38 | 4.44 | 0.94 | -3.50 |

The start (the 12-09 gains) is the best cell. Stronger flow damping crashes more (the fly fights each push with big tilts); weaker
haltere gain crashes more. **No new gains**; the wiring school ends here for gusts. What limits the fly in gusts is elsewhere: a push of
0.3 x weight every 0.3 s against a 1 mg body with ~1 m/s of control authority (hand controller 5.7 fruit, 25 crashes in 10 worlds).
Prediction (crashes halve, fruit up) **wrong**. Lesson for SCHOOLS.md: before ES on a noisy score, grid the one or two gains that matter on
fixed worlds; it is cheap (6 min) and it answers whether there is anything to find.
Next for the fly (my picks): a looming escape (the loom cell already exists: a fast-approaching object -> flee), and legs for take-off/landing.
