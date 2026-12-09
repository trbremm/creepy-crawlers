## 2026-12-09 14:25 — Neuron types rung 1b results: hold 0.35 to 0.51, but the chooser does not help the spider yet


Follows LOG 2026-12-09 13:47 (design). Cloud, 4 runs at a time, 3,000 steps each. Logs `neurons/results/r7_*.log`, `r8_*.log`; spider
results `spider/results/gap_choose_*.json`; new code: `SET_TRAIN`, `WIDE` in `neurons/chooser_school.py`, `spider/gap_choose_eval.py`.

### Round 7 (training scored from tick 4; test and bar unchanged)
| run | one (ties) N16 1x | kept (ties) 1x | ½x / 3x kept | N 32 one (ties) |
|---|---|---|---|---|
| WTA s1 lineage, +set4 | 0.85 | 0.45 | 0.40 / 0.41 | 0.92 |
| FLCURR s2 lineage, +set4 | 0.85 | 0.46 | 0.47 / 0.44 | 0.86 |
| fresh FLCURR s4 set4 | 0.25 | 0.18 | | |
| fresh FLCURR s5 set4 | 0.65 | 0.30 | | |
Prediction (kept 0.5-0.7, bar 0/2) was a little high: 0.45-0.46, bar 0/2. Recipe on fresh seeds: FLCURR now 3 of 5 seeds pick (s1, s2, s5).
Round 8 "more" (3,000 steps more, set4): WTA s1 lineage one (ties) 0.88, kept 0.51 (½x 0.76 / 0.36, 3x 0.87 / 0.49); FLCURR s2 lineage
0.86 / 0.45. **Hold bar still missed (best 0.51 vs 0.8), 0 of 2.** Best part: `chooser_i4pool_colsum_wta_s1_cont_cont_set4_cont_more`
(now in the live view; JS vs Python worst 2.7e-5).

### Spider radii with the chooser stacked on the shelf gap ring (`spider/gap_choose_eval.py`, hand stop, frames 500-509, 10 webs)
| picker | radii med 1x / 2x | cv med 1x / 2x | webs done 1x / 2x |
|---|---|---|---|
| hand rule (gap_eval_hand.json) | 16 | 0.07 | 10 |
| gap ring + argmax (reference) | 17 / 17 | 0.27 / 0.29 | 10 / 10 |
| gap ring alone | 31 / 33.5 | 0.71 / 0.91 | 7 / 7 |
| gap ring + chooser WTA s1 cont | 36.5 / 29.5 | 0.89 / 0.72 | 6 / 9 |
| gap ring + chooser FLCURR s2 cont | 42 / 34 | 0.99 / 0.89 | 6 / 8 |
| hand distance field + argmax | 15.5 / 15.5 | 0.25 / 0.25 | 10 / 10 |
| hand distance field + chooser WTA s1 cont | 23 / 21.5 | 0.63 / 0.57 | 10 / 10 |
| hand field normalized by its max + set4 chooser (diagnostic, 1x) | dist 23, gap 22 | 0.55 / 0.57 | 10 |
Diagnosis: the gap field is fine (argmax on it nearly the hand web); the chooser fails on it. On a plateau (one radius) it lights one
column off the middle and weakly (0.27); late gaps are narrow, so the field is faint (0.15-0.25), below what the school showed (0.25-1).

Round 8 WIDE=1 (options up to 5 columns, a third flat-topped, scene scale 0.15-1), from the set4 lineages: wide test (ties) one 0.70 /
0.74 (before 0.63-0.64; hand hysteresis on wide scenes 0.74, argmax each tick 0.49), kept 0.31-0.36; but the narrow test fell to 0.69
(ties) and ½x to 0.41-0.44. In the web: gap + wide chooser 28.5-30.5 / 26.5-30 radii, cv 0.81-0.82 / 0.74-0.76; distance field + wide
chooser 20-23 radii. A little better than before, far from argmax. **The chooser does not help the spider yet.**

### Reading
The spider needs "pick the best", the school taught "pick any near-best": the chooser picks a lesser option in 10-15% of all scenes, and a
web of 16 sequential radii cannot absorb that. Next: score on clear winners as hard as on ties (target = the true best when it leads by
> 10%), wide and faint options mixed in from the start with ½x kept; then retest in the web. Antenna commit (two options, full side flips)
is a different hold problem; left to the memory thread's bit for now.
