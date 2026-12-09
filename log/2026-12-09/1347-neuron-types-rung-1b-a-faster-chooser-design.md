## 2026-12-09 13:47 — Neuron types rung 1b: a faster chooser (design and predictions)


Owner 13:45 "do it" (to: faster settle, then the hold bar, then the chooser in the spider / antennae). Follows LOG 2026-12-09 12:06.

Test-time noise first (no training, N 16, 1x, 288 scenes): noise 0 / 0.05 / 0.1 on WTA s1 cont: kept (ties) 0.35 / 0.38 / 0.25;
FLCURR s2 cont 0.35 / 0.41 / 0.26. Small help at 0.05, harm at 0.1. Not the fix.

Round 7: score training from tick 4 (`SET_TRAIN=4`; the test window and bar stay from tick 8, unchanged: kept on ties >= 0.8, N 16,
1x-3x, >= 2 of 3 runs). Arms (3,000 steps each): continue WTA s1 cont and FLCURR s2 cont with SET_TRAIN=4; fresh FLCURR seeds 4 and 5
with SET_TRAIN=4 (to rate the recipe on new seeds).
Predictions: continued lineages settle faster and reach kept (ties) 0.5-0.7; the bar still missed (I guess 0 of 2); picks stay >= 0.8.
Fresh seeds: 1 of 2 picks >= 0.65.
