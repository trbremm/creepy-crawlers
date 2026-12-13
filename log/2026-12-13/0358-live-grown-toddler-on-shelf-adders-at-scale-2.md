## 2026-12-13 03:58 — Live-grown toddler on shelf adders at scale 2: the adult keeps most of it, the small sizes do not


Follows LOG 2026-12-13 03:29 (live-grown toddler on own senses) and 03:39 (adder input scale verified). `python biped/growth_live_parts.py --seed S --out biped/results/growth_live_parts_sS.json`: each growth step's gains and re-learned body sense, pressure velocity, support sums on shelf adder fsum_L1H3_sS at input scale 2, fresh worlds 900000-900007 x 2 sides, kick x3.

Recovered / 16: hand sums, then adders at 1/2x, 1x, 2x, 3x.

| seed | g = 0 | .25 | .5 | .75 | 1 |
|---|---|---|---|---|---|
| s1 | 16; 3 2 3 1 | 16; 13 14 15 16 | 16; 12 12 14 13 | 16; 7 11 12 12 | 15; 10 11 15 15 |
| s2 | 14; 6 9 9 8 | 5; 1 0 0 0 | 8; 3 4 7 7 | 0; 1 2 4 2 | 8; 5 5 3 8 |
| s3 | 0; 2 2 2 0 | 8; 7 6 3 0 | 12; 7 5 8 11 | 16; 6 8 8 8 | 16; 14 14 15 14 |

Adult on parts: s1 51/64, s2 21/64, s3 57/64 (hand sums 15, 8, 16 of 16). The gains schooled on the toddler's own rough senses tolerate the adders much less than the shelf gains did with ideal senses (186-191/192, LOG 03:39), above all on the toddler (s1 9/64). Two roughnesses (felt velocity, adder floor and its tick of lag) add up; these gains were never schooled with the adders in the loop.

Next (running): the same live growth with the scaled shelf adders in the school's loop (`growth_live.py --parts`), so the gains are tuned to the senses and the parts together.
