## 2026-12-09 15:19 — Seeing bug unit arrow: results, the normalizer helps the long bug a little; 24 units still short


Follows the design entry (14:22). Raw: `vision/results/seebug_arena_seeA*_c*.json`; table `vision/results/seebug_compare_A_unit.txt`.
10 conditions x 3 bugs x 30 worlds x 2 lengths; the same worlds as before. Paired against the OLD (summed) eye with the same seeds.

| eye of 12 units | 4 segments vs old eye | 8 segments vs old eye |
|---|---|---|
| raw averaged arrow (12-09 earlier) | -0.28 / +0.19 / +0.31 | -0.63 / -0.04 / +0.61 |
| probe gain | -0.44 / +0.03 / +0.16 | -0.16 / +0.14 / +0.84 |
| shelf normalizer | -0.32 / +0.07 / -0.07 | **+0.21 / +0.30 / +0.91** |

(seeds 1 / 2 / 3; food per minute about 13 at 4 segments, 10.5-11.2 at 8.) All of them beat the old two-eye bug at 8 segments by +1.8 to +2.6.

| eye of 8 / 24 units (seed 1) | 4 segments vs old eye | 8 segments vs old eye |
|---|---|---|
| raw | +0.20 / -0.71 | -1.32 / -1.06 |
| probe gain | **+0.81** / -1.79 | -0.68 / **+0.81** |
| normalizer | +0.38 / -1.14 | -0.37 / +0.17 |

**Against predictions.**
- R1 failed: the probe gain adds nothing at 12 units on average (-0.4 to +0.8; same as raw within noise).
- R2 mixed: at 8 units the gain helps the short bug (+0.8) but not the long one (-0.7); at 24 units it hurts the short bug (-1.8;
  gain 10 amplifies noise) and helps the long one (+0.8).
- R3 roughly held: the normalizer is level at 4 segments and the best at 8 segments (+0.2 to +0.9 against the old eye, 3 of 3 seeds).

**Reading.** A unit arrow (normalizer) brings the averaged eye level with the old eye at 4 segments and a little ahead at 8 segments
(3 of 3 seeds, by 0.2-0.9 food; better in 30-46 and worse in 28-40 of 90 worlds, so a small edge). The 24-unit eye stays weak for the
short bug whatever the arrow length: at 24 units the blob covers only a few ommatidia and the eye is noisy, so the length was not the
whole story there. The library Seer (shelf) is unchanged; `seebug.py` conditions `seeA<b>_cnorm` are the best seeing bug so far at 8 segments.
