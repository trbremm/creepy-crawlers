## 2026-12-09 12:06 — Neuron types, rung 1 results: inhibitory points let a ring choose (2 lineages), but hold misses its bar


Follows LOG 2026-12-09 10:32 (design and predictions). Cloud container, 4 runs at a time, 1 thread each, 3,000 steps per run (~10 min).
Code: `neurons/typed.py` (typed ring), `neurons/chooser_school.py` (school, baselines, INIT=wta|from:<run>, FLCURR), `neurons/diag.py`,
`neurons/export_js.py`. Results: `neurons/results/*.json` (round-1 files end `_v1`), training logs `neurons/results/*.log`.
All scores: N 16, 1x, 288 fresh scenes (130 ties), unless said. "one (ties)" = arrow over the last 10 on-ticks within half a column of a
right peak; "kept (ties)" = every tick 8..30 within half a column of the same right peak (the bar: >= 0.8 in >= 2 of 3 seeds).

### Round 1 (as designed; inhibitory points heard raw values, pool = mean over the ring)
| arm (seed 1) | one (ties) | kept (ties) |
|---|---|---|
| U untyped | 0.01 | 0.00 |
| IL local | 0.29 | 0.20 |
| IP pool | 0.26 | 0.16 |
| IPS pool slow | 0.28 | 0.18 |
All = copying the field (0.26 / 0.16). Predictions for U and IL right; for IP and IPS wrong (predicted 0.6-0.9).

### Why, and the fix (design change after round 1, said here plainly)
A quiet untyped point sits at -1, not 0. Inhibitory points heard those -1s through the kernel, so losers made inhibition weaker and the pool
stayed near 0 (pool 0.37 with a hand-set ring; gain made no difference). Two changes in `typed.py`:
- inhibitory listeners hear **rates**: relu(h) of their senders, and have no self term;
- `POOLNORM=colsum`: pool = sum over columns of each column's mean inhibitory rate (density-safe; one winner among N columns is not 1/N).
  The tag is now saved in the part (`poolnorm`); old runs were stamped (round 1 = mean).
A hand-set winner-take-all ring (A 3, E bias -2, input gain 4, weak + kernel, pool gain 3): one (ties) 0.34, kept 0.14 untrained
(`chooser_hand_wta_ki4.json`); the same start with no inhibitory points: 0.25 / 0.19 (`_ki0`).

### Rounds 2-6 (all POOLNORM=colsum, pool arms)
| arm | seeds | one (ties) | kept (ties) |
|---|---|---|---|
| random start: pool / pool slow / local (rate-hearing) | 1 each | 0.26 / 0.25 / 0.28 | 0.15 / 0.13 / 0.16 |
| **WTA start (INIT=wta), lr 0.01** | s1 s2 s3 | **0.74** / 0.28 / 0.24 | 0.33 / 0.22 / 0.20 |
| WTA start, slow inhibition (TAUI 0.3) | s1 s2 s3 | 0.55 / 0.51 / 0.25 | 0.17 / 0.15 / 0.20 |
| WTA start, lr 0.002 | s1 s2 s3 | 0.28 / 0.21 / 0.27 | 0.12 / 0.20 / 0.09 |
| WTA start, NO inhibitory points (control) | s1 | 0.23 | 0.17 |
| WTA start + flicker grown in over 1,500 steps (FLCURR) | s1 s2 s3 | 0.67 / 0.67 / 0.31 | 0.28 / 0.26 / 0.08 |
| continued 3,000 steps: WTA s1 | | **0.82** | 0.35 |
| continued: WTA slow s1 | | 0.63 | 0.22 |
| continued: FLCURR s2 | | **0.83** | 0.35 |

The two continued lineages off the training point (one on ties): WTA s1 cont ½x 0.80, 2x 0.81, 3x 0.82, N 12 0.83, N 24 0.87, N 32 0.87;
FLCURR s2 cont ½x 0.83, 2x 0.81, 3x 0.80, N 12 0.83, N 24 0.89, N 32 0.82 (trained on N 12-20). Released 0.98-1.00 in every run.
Reference: argmax each tick 0.67 / 0.22; hand hysteresis rule 1.00 / 0.97.

### Reading
- **Choosing works with inhibitory points, not without** (same start, no inhibitory points: 0.23). It does not come from a random start
  (0 of 7 runs); the school needs a hand-set winner-take-all start (scaffolding: the type tags and the starting regime are hand-set,
  everything is then trained). Rate: plain WTA start 1/3, flicker curriculum 2/3 (0.67 vs 0.31). Two lineages beat the tick argmax by
  15 points on ties and hold it from ½x to 3x and 12 to 32 columns.
- **Holding misses the bar in every run** (best 0.35 vs 0.8). Diagnosis (`neurons/diag.py`, measured after seeing the results): the ring
  settles slowly. Kept counted from tick 8 / 12 / 16 / 20: 0.34 / 0.58 / 0.69 / 0.75 (WTA s1 cont), 0.32 / 0.57 / 0.67 / 0.74 (FLCURR s2
  cont); median first tick on the final pick 9. So most scenes, once settled, stay; the window starts too early for this ring.
- Lower learning rate does not keep the WTA start (0/3); slow inhibition helps a fresh seed keep picking (2/3 partial) but holds worse.
- Note: the first diag runs were made without POOLNORM set and gave wrong numbers; fixed by saving the tag in the part.
- Not shelved (bar missed). Parts stay in `neurons/runs/`.

### Site
New page `docs/neurons/` with the live ring (WTA s1 cont at 1x and 2x, exported numbers; `node docs/neurons/check.js`: worst |JS - Python|
1.6e-5 at 1x, 5.2e-5 at 2x over 120 ticks); landing button; journal line.

### Next
Faster settle (score from tick 4; stronger pool start), then the hold bar; then try the chooser where it is needed (spider gap pick,
antenna commit, decision selector, set/reset for the memory bit). Next types per `neurons/PLAN.md`.
