# Small-world shortcuts: is the shuffled sheet better because its paths to the read-out are short?
Written 2026-12-05 ~10:30 UTC, before any training run (only the 20-step smoke test of the code, discarded).

## Background (cog_orient/RESULTS.md, finding 4)
The ordered time x order sheet (V4) was beaten on almost every exam by the same sheet with its wiring shuffled (V6),
3 seeds each. Guess: the shuffle shortens the paths from the 8 input cells to the read-out cell. With 20 settles,
the ordered sheet needs 10-17 settles just to carry an input to the read-out (mean 13.5 hops); the shuffled one 1-6
(mean 3.1-3.75).

## Lobes (code: smallworld.py; task, exams, training identical to cog_orient final runs:
RULE_INIT=1.0, lr 3e-3, cosine, 3000 steps, batch 128, seeds 0-2)
All new lobes = V4's sheet + one extra "shortcut" neighbour slot (5,553 weights vs V4's 4,785).
- S0: slot always empty (matched baseline).
- S1 / S5 / S20: 2 / 9 / 35 long-range directed links added (1%, 5%, 20% of the 174 lattice links), random per seed.
- S20loc: 35 extra links, but local (source within 2 steps on the lattice). Same added wiring, no long range.
- NEAR: no shortcuts; read-out moved to cell (t=4, order=1), the middle of the input block one layer up.
  Path-matched control: mean 3.0, max 5 hops, like V6.
- V4, V6: reused from cog_orient (same code and settings, cloud CPU); V4 seed 0 re-run here as a reproducibility check.

Input -> read-out hop counts (computed before training, `python smallworld.py stats`), mean per seed:
| lobe | s0 | s1 | s2 |
|---|---|---|---|
| S0, V4 | 13.5 | 13.5 | 13.5 |
| S1 | 6.0 | 11.5 | 10.75 |
| S5 | 10.5 | 6.88 | 9.75 |
| S20 | 3.12 | 4.88 | 3.0 |
| S20loc | 10.5 | 11.0 | 11.25 |
| NEAR | 3.0 | 3.0 | 3.0 |
| V6 (shuffled) | 3.12 | 3.75 | 3.5 |
(Note: 1% and 5% are noisy: whether a link lands on the path matters more than how many there are.
So the 15 shortcut-slot runs also give a dose-response in path length, not only in link count.)

## Metric
"mean9" = mean error over the 9 exams; also falls and g2.5 separately. "Gap" = V4 minus V6 on the 3-seed mean
(V4 mean9 ~0.19, V6 ~0.13; falls 0.10 vs 0.06).

## Predictions
- P-SW0 (sanity): S0 within 20% of V4 on mean9 and falls (the empty slot changes nothing).
- P-SW1 (the path hypothesis, main test): NEAR, which has no shortcuts and no shuffle, closes at least half the
  V4 -> V6 gap on mean9 and on falls (3-seed means).
- P-SW2: S20 closes at least half the gap on mean9 and falls (3-seed means).
- P-SW3: S20loc (same number of added links, but local) closes less than a quarter of the gap: added wiring alone does
  not help, the range does.
- P-SW4 (dose-response): over the 15 runs S0, S1, S5, S20, S20loc, mean9 rises with the mean hop count:
  Spearman rho >= 0.6. In particular S1 seed 0 (6.0 hops) beats S1 seeds 1 and 2 (10.75-11.5 hops).
- P-SW5: nothing here extrapolates to stronger gravity: every lobe >= 0.20 at g2.5 in every seed.
  Short paths fix trainability, not the magnitude problem.

How to read the outcomes:
- P-SW1 and P-SW2 hold -> path length is the explanation; local volumes need short paths to their read-out
  (shortcuts, or a read-out placed near the inputs).
- P-SW2 holds, P-SW1 fails -> long-range mixing helps beyond path length (e.g. information arriving from many places at once).
- Both fail, V6 still best -> something else about the shuffle (broken slot meaning, boundaries) is doing the work.
