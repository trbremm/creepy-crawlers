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
