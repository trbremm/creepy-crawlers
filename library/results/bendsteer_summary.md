| segments | turning | turn radius m | sideways (turn / slalom / back slalom) | trailing end off path m (turn / slalom / back slalom) | food per minute, head first (bugs A B C) | food per minute, tail first |
|---|---|---|---|---|---|---|
| 6 | legs steer, stiff body (as before) | 3.8 | 0.286 / 0.262 / 0.266 | 0.28 / 0.78 / 0.79 | 12.0 (12.8 11.2 12.0) | 12.0 (12.5 11.7 11.8) |
| 6 | hand follow-the-leader rule | 4.5 | 0.115 / 0.101 / 0.105 | 0.14 / 0.15 / 0.17 | 13.6 (14.0 12.7 14.2) | 10.8 (10.2 11.0 11.2) |
| 6 | bend board (relay pieces by distance) | 4.1 | 0.128 / 0.130 / 0.128 | 0.13 / 0.16 / 0.14 | 12.8 (12.7 13.2 12.7) | 11.7 (11.8 12.0 11.3) |
| 6 | bend board, trained FOLLOW cells by distance | 4.0 | 0.131 / 0.123 / 0.126 | 0.13 / 0.16 / 0.14 | 13.2 (13.5 13.7 12.3) | 12.7 (12.2 13.3 12.7) |
| 12 | legs steer, stiff body (as before) | 9.5 | 0.218 / 0.195 / 0.191 | 1.66 / 2.04 / 2.03 | 4.7 (6.5 4.3 3.3) | 2.0 (2.7 1.2 2.2) |
| 12 | hand follow-the-leader rule | 3.3 | 0.120 / 0.096 / 0.095 | 0.60 / 0.67 / 0.68 | 17.2 (17.3 17.2 17.0) | 15.0 (14.7 14.5 15.8) |
| 12 | bend board (relay pieces by distance) | 2.8 | 0.141 / 0.152 / 0.141 | 0.61 / 0.61 / 0.64 | 14.0 (14.8 13.7 13.5) | 14.2 (16.0 12.2 14.3) |
| 12 | bend board (relay pieces by distance) + legs steer | 3.0 | 0.124 / 0.183 / 0.189 | 1.44 / 1.86 / 2.02 | 13.4 (14.3 12.7 13.3) | 10.4 (10.8 10.5 10.0) |
| 12 | bend board, trained FOLLOW cells by distance | 2.7 | 0.143 / 0.148 / 0.139 | 0.67 / 0.63 / 0.65 | 17.6 (18.2 18.2 16.3) | 16.3 (16.3 16.5 16.2) |
| 16 | legs steer, stiff body (as before) | 15.0 | 0.183 / 0.164 / 0.158 | 3.42 / 3.68 / 3.68 | 1.8 (1.8 1.8 1.7) | 0.4 (0.5 0.5 0.3) |
| 16 | hand follow-the-leader rule | 3.0 | 0.121 / 0.094 / 0.085 | 1.38 / 1.51 / 1.59 | 18.3 (18.8 18.7 17.3) | 16.8 (16.8 17.0 16.7) |
| 16 | bend board (relay pieces by distance) | 2.7 | 0.136 / 0.158 / 0.154 | 1.47 / 1.40 / 1.55 | 13.7 (14.2 15.3 11.5) | 12.7 (13.2 14.7 10.2) |
| 16 | bend board, trained FOLLOW cells by distance | 2.7 | 0.135 / 0.162 / 0.148 | 1.49 / 1.46 / 1.54 | 18.2 (19.0 17.5 18.2) | 15.9 (14.8 18.3 14.7) |
| 12 | bend board (relay pieces by distance) at 0.5x density | 2.4 | 0.152 / 0.156 / 0.157 | 0.80 / 0.66 / 0.75 | 15.8 (15.3 17.2 15.0) | 16.4 (16.0 17.0 16.2) |
| 12 | bend board (relay pieces by distance) at 2x density | 3.4 | 0.124 / 0.132 / 0.121 | 0.59 / 0.61 / 0.66 | 15.3 (16.2 15.3 14.3) | 13.4 (12.7 13.7 14.0) |
| 12 | bend board (relay pieces by distance) at 3x density | 4.3 | 0.110 / 0.111 / 0.102 | 0.62 / 0.65 / 0.70 | 13.8 (14.2 14.2 13.0) | 14.3 (14.5 15.3 13.0) |
| 12 | bend board, trained FOLLOW cells by distance at 0.5x density | – | – / – / – | – / – / – | 15.1 (15.2 14.3 15.8) | 14.7 (14.8 15.3 14.0) |
| 12 | bend board, trained FOLLOW cells by distance at 2x density | – | – / – / – | – / – / – | 17.2 (17.5 17.3 16.7) | 16.3 (16.3 16.7 15.8) |
| 12 | bend board, trained FOLLOW cells by distance at 3x density | – | – / – / – | – / – / – | 15.9 (15.8 16.5 15.5) | 15.9 (15.7 16.0 16.0) |
| 16 | bend board, trained FOLLOW cells by distance at 2x density | – | – / – / – | – / – / – | 16.1 (16.0 16.2 16.2) | 15.7 (15.0 16.8 15.2) |

Each row: bugs A, B, C (toy part mixes). Turn: steer 0.5 held 8 s after 4 s straight; slalom: steer +-0.5 switched every 3 s; one start per bug and sign (6 runs per cell). Sideways = share of segment-centre motion across the segment's own axis (0.5 s windows). Food: bug.py arena (20 m disc, 10 food, 60 s), 6 worlds per bug and direction; tail first the eyes sit at the tail. FOLLOW rows: the shelved cell follow_chain_avg_s3 (1 of 3 seeds holds at 16 segments; all 3 at 12; LOG 2026-12-09 09:08).
