## 2026-12-13 02:21 — Vision ladder rung 5a: figure from flow needs a medulla that reports local motion, probe and design


Overnight (person 12-13 02:16: "coordinate a few lines of research and monitor integration opportunities"). Session claude:qrvqbe.

**Probe** (`vision/figure_probe.py`, 96 worlds per condition, shelf eye glam_s2 + gmed_port_s1_c13 at 1/2/3x): share of ticks the locator
picks a column within +-1 of a small bar moving on its own (chance 0.25):

| eye | still bg: raw / ratio | moving bg: raw / ratio | camouflage (control, should be ~chance) | brightness contrast |
|---|---|---|---|---|
| 1x | 0.42 / 0.40 | 0.32 / 0.32 | 0.36 / 0.32 | 0.61-0.62 |
| 2x | 0.54 / 0.45 | 0.32 / 0.35 | 0.42 / 0.36 | 0.63-0.64 |
| 3x | 0.56 / 0.48 | 0.33 / 0.34 | 0.44 / 0.36 | 0.60-0.61 |

The shelf medulla cannot pull a figure out of a moving background (0.32-0.35, barely above chance) and scores HIGHER on the camouflage
control than on the real case: its per-column read-outs respond to the bar's edges, not to its relative motion. Dividing each column by its own
loudness (ratio) does not help. Reason: its school (gap.py) gave every column the same target, the whole scene's slide, so no column ever
learned its own motion.

**Next school** (`vision/localmed.py`, running): warm start from the shelf medullas s1/s5/s6, frozen glam_s2, 1,500 steps, density 1 for 300 steps
then 1-3x; scenes with a background and a figure at its own speed (20% camouflaged), target per column = the slide of what covers it; a quarter
plain wide-field scenes. **Predictions:** (1) moving-bg figure found >= 0.55 at 2-3x in 3/3; (2) camouflage stays <= 0.35 (near chance);
(3) wide-field sign scores within 0.03 of the shelf medulla. Would change my mind: if (1) holds only with camouflage also high, the part learned
edges, not relative motion.

### Results (added 02:55): the local-motion school failed 3/3, and the reason is the eye, not the school

`SEED=1|5|6 python -B vision/localmed.py` (1,500 steps, 10 min each). Figure found within +-1 column on a MOVING background (chance 0.25):

| seed | shelf medulla 1x / 2x / 3x | local school 1x / 2x / 3x | camouflage control, local (should be ~chance) |
|---|---|---|---|
| 1 | 0.34 / 0.35 / 0.33 | 0.35 / 0.38 / 0.34 | 0.36 / 0.39 / 0.36 |
| 5 | 0.28 / 0.34 / 0.34 | 0.30 / 0.35 / 0.33 | 0.33 / 0.37 / 0.38 |
| 6 | 0.30 / 0.34 / 0.38 | 0.33 / 0.37 / 0.39 | 0.26 / 0.31 / 0.33 |

Against the predictions: (1) >= 0.55 at 2-3x: **failed 3/3** (0.33-0.39). (2) camouflage <= 0.35: mixed (0.26-0.39). (3) wide-field sign
scores within 0.03: held at 1-3x (e.g. s1 N12 2x 0.916 -> 0.908; s5 0.918 -> 0.905; s6 0.916 -> 0.895, 0.02).
The school's loss fell 0.10-0.11 -> 0.072-0.080 on fresh scenes (2x), but the correlation between each column's deviation from the eye mean
and the true local-motion deviation only moved 0.11-0.15 -> 0.12-0.18 (`vision/localmed_corr.py`, 4 x 32 scenes): it learned the shared flow
better, not the local one.

**Hand baseline says the eye itself cannot carry it.** A hand Reichardt detector per column (`LN=12 LW=1 python -B vision/local_emd_baseline.py`) (high-passed input, both neighbours, 1-4 tick
smoothing) on the same scenes: local-motion correlation 0.14-0.26 at 12 columns; with contrast normalisation (divide by local energy, the
fly medulla's divisive normalisation) 0.20-0.28. A bigger eye with a wider figure does not help: 24 columns, 2x width 0.12-0.24; 32 columns,
2.5x width 0.05-0.20. The shelf medulla at 32 columns, 2.5x figure (`FN=32 FW=2.5 FSUF=_n32w25 python -B vision/figure_probe.py`): 0.18-0.20
on every condition, camouflage included (chance 0.09); at 12 columns, 2x figure (`_n12w2`): 0.26-0.32, camouflage 0.30-0.32.

**Reading.** A motion detector's local output is set mostly by the local texture's contrast and spatial frequency, not by the local speed.
This is the same fault as rung 2c (the whole eye reads one turn +-70% across textures), but locally there is nothing to average it away:
a column's deviation from the mean is mostly "this patch is busier", whatever moves. Dividing by local loudness (ratio locator, contrast
normalisation) cuts little. So rung 5 is blocked by speed constancy at the column level, and figure-from-flow by magnitude looks wrong.

**Next (not run):** use what does survive loudness, the SIGN: a column whose smoothed motion has the opposite sign to the shared flow
(the fly's figure-detection cells respond to relative, opposing motion), or the timing of motion onsets. Also test with the moire speed reader
per patch. Weights `runs/gmed_local_s{1,5,6}.pt` kept as a failed arm (not on the shelf).
