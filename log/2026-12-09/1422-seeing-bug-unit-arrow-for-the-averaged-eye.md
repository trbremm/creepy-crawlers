## 2026-12-09 14:22 — Seeing bug: unit arrow for the averaged eye (probe gain or shelf normalizer): design and predictions


Follows the seeing-bug results entry (12-09, arrow length sets the food). Coordinator pointed to the shelf's tools for this: the sleep
probe (library/calib.py; fly EYECAL) and the normalizer cell (fly/normcell.py, `norm_avg_s<b>`). Nothing new trained.

**Code.** `vision/seebug.py` `SeerA(..., cal)`: `cal` = probe gain (show this eye one full blob at 24 bearings, 60 ticks; divide the arrow by
the mean length: 0.645 / 0.853 / 0.100 at 8 / 12 / 24 units, seed 1) or `norm` (the arrow goes through the shelf normalizer cell, one tick
later; checked: a half-strength blob gives an arrow of length 1.006). Conditions `seeA<b>[_N<n>]_c<cal>`.

**Run.** seeA1/2/3 with `_ccal` and `_cnorm` at 12 units; seeA1_N8 and seeA1_N24 with both. Same bugs, worlds, lengths as before.

**Predictions.**
- R1: probe gain at 12 units: +0.3 to +1 food over the raw new eye (the arrow goes from 0.82 to about 1, as the old eye's).
- R2: probe gain fixes 8 units (back to the old eye's food); at 24 units the gain of 10 also amplifies noise: unsure, within 1 food of raw.
- R3: the normalizer loses the distance cue (every food gives a unit arrow), so it turns hard even at far food: at 4 segments better than
  raw, at 8 segments about equal.
- Merge rule (owner 12-08 23:32): if either beats the old summed eye on these worlds, it becomes the seeing bug's default.
