## 2026-12-12 22:13 — Vision ladder rung 0: an adapting photoreceptor ring in front of the frozen eye, design and predictions


Follows the rung 2b entry. Script `vision/photo.py` (docstring = design). Session claude:qrvqbe. Seeds 1, 2, 3; 2,000 steps; ½-3x.

**Scaffold check first** (`/tmp` script, numbers here; eye s1, 48 drums): the hand Weber filter y = 0.45 + 0.45 (x - LP)/(LP + 0.05) in front
of the frozen eye, tau 20: false-motion sd 0.016-0.021 (shelf medulla) and 0.012-0.015 (still-schooled medulla) at eye 1-3x and light
0.5-1.5; signal 0.19-0.24 (shelf) and 0.16-0.20 (still); offsets -0.05 to -0.15 (shelf) but only -0.03 to 0.00 with the still medulla.
Dim light keeps the signal (0.187 at light 0.5 vs 0.208 at 1). tau 10: false 0.012-0.018, signal 10-15% lower. So the teacher meets the bar,
and the still-schooled medulla plus adaptation in front compound (the offset goes away).

**Predictions.** (1) The photoreceptor alone matches its teacher at corr >= 0.9 at 1-3x, 3/3 (lamina-type change parts reached 0.8-0.95).
(2) In front of the frozen eye: false sd <= 0.025 at eye 1-3x in >= 2/3 seeds, signal >= 0.8 of the hand filter's. (3) ½x stays chance
(the medulla is the limit there). Would change my mind: corr >= 0.9 alone but false motion >= 0.04 in the drum -> the part's small errors
are exactly the static pattern the medulla reads, so it must be schooled end to end through the frozen eye (loss = eye's false report).

### Result (~6 min school + ~5 min tests per seed; `vision/results/gphoto_s{1,2,3}.json` / `.log`, weights `vision/runs/gphoto_s*.pt`)

Alone against the teacher (fresh scenes): corr 0.50-0.60 at 1x, 0.56-0.65 at 2x, 0.61-0.66 at 3x, 0.36-0.42 at ½x (rmse 0.11-0.14).
**Prediction 1 failed** (>= 0.9): one ring of 16-point column parts does not learn the divisive Weber filter well.

In front of the frozen eye (eye s1 2x, light 1; false sd / signal / signal-to-false):

| front | shelf medulla | still-schooled medulla |
|---|---|---|
| none | 0.049 / 0.232 / 4.7 | 0.030 / 0.190 / 6.4 |
| hand Weber filter (scaffold) | 0.019 / 0.208 / 10.7 | 0.014 / 0.171 / 12.0 |
| learned, s1-s3 | 0.010-0.015 / 0.055-0.090 / 5.2-6.4 | 0.006-0.008 / 0.049-0.078 / 8.1-9.9 |

At 1-3x the learned front keeps false sd 0.004-0.016 (3/3) but passes only 0.04-0.11 of signal (hand 0.17-0.24); dim light (0.5) 0.013-0.031
(hand 0.155-0.187): it does not adapt its gain. ½x: chance with any front.
**Prediction 2: half held** (false motion <= 0.025 in 3/3), **signal failed** (0.25-0.5 of the hand filter's, bar 0.8). The learned ring is
mostly a quiet, attenuating pass, not an adapting one. With the still-schooled medulla it still beats no front on signal-to-false (8.1-9.9
vs 6.4, 3/3), but not the scaffold (12.0).

**Decision (Director).** Before spending more on the photoreceptor school, test whether a cleaner eye helps the creature at all: rerun the
whole copy chain (F, G, steadying cell S, hand integrator) on the best eye available, scaffold front + still-schooled medulla
(VEYE=med=gmed_still_s1,front=hand; ESUF=SUF=_clean), 3 seeds. If steadying improves to slip <= 0.6 with wobble <= 0.03, the eye's signal-
to-false ratio is the limit and the photoreceptor school deserves a deeper try (a field part or a slow pool, schooled end to end through the
frozen eye). If not, the limit is in the loop, and the ladder moves on to rung 5.
