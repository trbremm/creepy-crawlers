## 2026-12-12 22:35 — Vision ladder: a cleaner eye does not steady the bug; the eye's speed depends on the texture


Follows the rung 0 entry (decision: rerun the copy chain on the cleanest eye). Session claude:qrvqbe.

**Run.** `vision/run_clean_chain.sh s` for s = 1, 2, 3 with `VEYE=med=gmed_still_s1,front=hand ESUF=_clean SUF=_clean`: forward cell F, inverse cell G
(efference.py), hand integrator tuning (steady.py JOB=hand), steadying cell S (JOB=school), board test (JOB=test). Eye = hand Weber front +
frozen glam_s2 + still-schooled medulla s1: false motion 0.014 vs 0.049 for the shelf eye (signal-to-false 12 vs 4.7).
Raw: `vision/results/eff_{fwd,inv}_clean_s*.json`, `steady_hand_clean.json`, `steady_school_clean_s*.json`, `steady_test_clean_s*.json`.

**Result** (eye 2x, cells 2x; slip / wobble):

| seed | G old -> clean | S old -> clean | hand old -> clean |
|---|---|---|---|
| 1 | 0.80 / 0.052 -> 0.90 / 0.065 | 0.84 / 0.016 -> 0.88 / 0.007 | 0.74 / 0.049 -> 0.76 / 0.045 |
| 2 | 0.97 / 0.082 -> 1.13 / 0.074 | 0.80 / 0.018 -> 0.85 / 0.014 | 0.70 / 0.044 -> 0.77 / 0.054 |
| 3 | 0.79 / 0.048 -> 0.83 / 0.044 | 0.80 / 0.021 -> 0.84 / 0.011 | 0.75 / 0.059 -> 0.91 / 0.112 |

F on the clean eye: corr with the eye 0.72-0.73 at ½-3x (3/3), hand FIR 0.74: no better than on the old eye (0.73-0.83).

**Against the 21:38 reading.** Refuted. A 3.5x cleaner eye at rest leaves steadying as bad or slightly worse (3/3 seeds, every arm). The still-
scene false motion was real but it is not what limits the reflex.

**What does.** Probe (`vision/gain_probe.py`, 64 drums at a held turn of +-0.2): the eye's report per drum has mean 0.23 and sd 0.16, a spread of
**70% across textures at the same speed** (clean eye 73%). It is not explained by contrast (corr -0.14 / 0.07) or by the texture's light
gain (0.28 / 0.25). This is how correlation-type motion detectors behave: they report temporal frequency (speed times the texture's spatial
frequency), not speed. With a 70% gain spread, the forward cell can only predict the average (corr capped near 0.75, as the FIR), every
residual carries a share of the bug's own turn, and any reflex is mis-sized per texture. The steadying cell's choice of low gain is the
right answer to that.

**Decision (Director).** The next rung is speed constancy: the eye's report of a turn must not depend on the texture (target: spread across
textures <= 25% at 1-3x, sign scores kept). Candidate schools, cheapest first: (1) the medulla schooled with a loss on the drum-wide mean
across many textures (it was schooled per column, on mixed scenes whose speed changes); (2) two medulla strata with different spatial
reach pooled (the fly's wide-field cells sum detectors with different tunings); (3) a gain-normalizing cell on the copy (F's prediction
used to estimate the current texture's gain from own turns: the person's two-way route used for calibration). Option 3 fits the ladder's core
best and needs no new eye. Rung 5 (figure from flow) waits for this, because a per-column residual would be dominated by the same gain errors.
The adapting lamina, still-schooled medulla and photoreceptor front stay leads only; none goes on the shelf.
