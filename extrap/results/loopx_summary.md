# Extrapolation as looping: results (`loopx.py`, 3,000 steps)

## add

Whole-number accuracy %, random / carry chain. Looped models at T = 4W; plain at its own depth L = 18; "cyc" = plain stack repeated to 4W.

| model | seed | n8 | n16 | n32 | n64 | n128 | n256 |
|---|---|---|---|---|---|---|---|
| coarse | 1 | 94 / 100 | 40 / 94 | 11 / 41 | 0 / 16 | 0 / 3 | 0 / 3 |
| coarse | 2 | 4 / 47 | 0 / 46 | 0 / 39 | 0 / 23 | 0 / 20 | 0 / 22 |

Looped models, settle sweep (k × W), random / chain at 64 bits:

| model | seed | T=1W | T=2W | T=4W | T=8W | T=16W |
|---|---|---|---|---|---|---|
| coarse | 1 | 0 / 19 | 0 / 23 | 0 / 16 | 1 / 18 | 0 / 23 |
| coarse | 2 | 0 / 4 | 0 / 9 | 0 / 23 | 0 / 30 | 0 / 29 |

Eigen dial (recurrent kernel × g at test), random / chain at 8 and 64 bits, T = 4W:

| model | seed | 0.8 | 0.9 | 1.0 | 1.1 | 1.25 |
|---|---|---|---|---|---|---|
| coarse | 1 | 90/100 · 2/68 | 93/100 · 0/44 | 94/100 · 0/16 | 90/100 · 0/6 | 70/100 · 0/0 |
| coarse | 2 | 4/44 · 0/26 | 4/43 · 0/26 | 4/47 · 0/23 | 5/73 · 0/19 | 4/62 · 0/10 |

## mvplace

Dot lands on the right cell, %. Looped models at T = 2W; plain at L = 24; "cyc" = plain stack repeated to 2W. Training |v| <= 4.

| model | seed | v1 | v2 | v4 | v6 | v8 | v12 | v16 | v24 |
|---|---|---|---|---|---|---|---|---|---|
| plain T=L | 1 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 |
| plain cyc T=2W | 1 | 40 | 4 | 0 | 4 | 0 | 0 | 0 | 0 |
| tied | 1 | 81 | 100 | 100 | 0 | 0 | 0 | 0 | 0 |
| coarse | 1 | 100 | 100 | 95 | 0 | 0 | 0 | 0 | 0 |
| coarse | 2 | 96 | 100 | 95 | 11 | 0 | 0 | 0 | 0 |
| coarse | 3 | 96 | 100 | 58 | 11 | 0 | 0 | 0 | 0 |

Looped models, settle sweep (k × W), at |v| = 12:

| model | seed | T=1W | T=2W | T=4W | T=8W |
|---|---|---|---|---|---|
| tied | 1 | 0 | 0 | 0 | 0 |
| coarse | 1 | 0 | 0 | 0 | 0 |
| coarse | 2 | 0 | 0 | 0 | 0 |
| coarse | 3 | 0 | 0 | 0 | 0 |

Eigen dial (recurrent kernel × g at test), at |v| = 4 and 12, T = 2W:

| model | seed | 0.8 | 0.9 | 1.0 | 1.1 | 1.25 |
|---|---|---|---|---|---|---|
| tied | 1 | 26 · 1 | 96 · 0 | 100 · 0 | 91 · 0 | 9 · 0 |
| coarse | 1 | 95 · 0 | 95 · 0 | 95 · 0 | 87 · 0 | 47 · 0 |
| coarse | 2 | 43 · 0 | 91 · 0 | 95 · 0 | 77 · 0 | 40 · 0 |
| coarse | 3 | 70 · 0 | 70 · 2 | 58 · 0 | 45 · 0 | 30 · 0 |

## mvrate

Dot lands on the right cell, %. Looped models at T = 2W; plain at L = 24; "cyc" = plain stack repeated to 2W. Training |v| <= 4.

| model | seed | v1 | v2 | v4 | v6 | v8 | v12 | v16 | v24 |
|---|---|---|---|---|---|---|---|---|---|
| coarse | 1 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 |
| coarse | 2 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 |
| coarse | 3 | 96 | 100 | 100 | 4 | 2 | 0 | 0 | 0 |

Looped models, settle sweep (k × W), at |v| = 12:

| model | seed | T=1W | T=2W | T=4W | T=8W |
|---|---|---|---|---|---|
| coarse | 1 | 0 | 0 | 0 | 0 |
| coarse | 2 | 0 | 0 | 0 | 0 |
| coarse | 3 | 4 | 0 | 11 | 0 |

Eigen dial (recurrent kernel × g at test), at |v| = 4 and 12, T = 2W:

| model | seed | 0.8 | 0.9 | 1.0 | 1.1 | 1.25 |
|---|---|---|---|---|---|---|
| coarse | 1 | 46 · 0 | 76 · 0 | 100 · 0 | 86 · 0 | 46 · 0 |
| coarse | 2 | 49 · 0 | 82 · 0 | 100 · 0 | 100 · 0 | 88 · 0 |
| coarse | 3 | 0 · 0 | 24 · 0 | 100 · 0 | 29 · 4 | 7 · 4 |
