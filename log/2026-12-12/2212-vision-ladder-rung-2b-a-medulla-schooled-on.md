## 2026-12-12 22:12 — Vision ladder rung 2b: a medulla schooled on still scenes, results


Follows the 1b entry (adapting lamina, no gain). Run: `SEED=1,5,6 python -B vision/stillmed.py` (1,000 steps, warm start from the shelf
medullas gmed_port_s{1,5,6}_c13 on frozen glam_s2, 1-3x, a third still scenes, light 0.3-1.6, contrast 0.4-1.6), ~12 min each.
Raw: `vision/results/gmed_still_s{1,5,6}.json` / `.log`; weights `vision/runs/gmed_still_s*.pt`. Session claude:qrvqbe.

Drum probe (48 fresh drums; false = sd across still drums of the eye's mean report; signal = report at a 0.2 turn), old -> still-schooled:

| seed | false 1x | false 2x | false 3x | signal 2x | sign on moving scenes 1/2/3x (N12) |
|---|---|---|---|---|---|
| 1 | 0.057 -> 0.041 | 0.049 -> **0.030** | 0.052 -> 0.038 | 0.232 -> 0.190 | 0.90/0.92/0.89 -> 0.92/0.93/0.93 |
| 5 | 0.047 -> 0.041 | 0.049 -> 0.036 | 0.054 -> 0.046 | 0.218 -> 0.187 | 0.92/0.92/0.89 -> 0.92/0.92/0.90 |
| 6 | 0.089 -> 0.057 | 0.074 -> 0.053 | 0.070 -> 0.050 | 0.226 -> 0.181 | 0.90/0.92/0.88 -> 0.89/0.93/0.90 |

Signal-to-false ratio at 2x: 4.7 -> 6.4, 4.4 -> 5.2, 3.1 -> 3.4. Offsets (constant false turn) smaller in seed 1 (-0.06 -> -0.01), unchanged
in 5, mixed in 6 (1x 0.32 -> 0.22). ½x: chance before and after (known limit). Dim light (0.5): signal halves for both (no adaptation of size).

**Against predictions.** False sd <= 0.025: **failed** 3/3 (best 0.030). Motion skill within 0.03: **held** (equal or better, 3/3).
Signal >= 0.8 of old: held (0.80-0.83). So still scenes help by about a quarter to a third, not the 3x the hand filter in front gives (0.014).

**Reading.** Both schools that touch the existing layers (lamina 1b, medulla 2b) leave most of the false motion. What works is taking the still
texture out of the INPUT before any point hears it (the hand filter: 0.45 + x - LP_10(x)). In a fly that is the photoreceptor's own adaptation,
a stage in front of the lamina. Next school: an adapting photoreceptor ring in front of the frozen lamina (port input only), the hand filter as
teacher and control, the medulla frozen (old and still-schooled); bar: false sd <= 0.02 with signal >= 0.8, 1-3x, 3 seeds, and it must also
keep the signal's size in dim light (0.5) where both current eyes halve. Then the copy pair and steadying on the best eye.
