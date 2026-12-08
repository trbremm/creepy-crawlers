## 2026-12-08 16:11 — Shelf retrain with averaged links: design and predictions


Owner (12-08 16:07, project chat): "yes" to retraining the whole shelf with the averaging rule (CLAUDE.md, PR 42).

**Scope.** Every field-port part schooled in `library/school.py`: relay, seek (v3), nangle, angle, leg, mult, antenna (v3), and the wave
chain (body, invert; schooled until now in `ribbon/fieldport.py`, now also as `JOB=wave_body|wave_invert` in school.py with the same
task, clock and port joins). 3 seeds each. Not here: vision bearing/steer (the vision thread is retraining them with the rule) and the
tentacle cells (two fixed message slots per cell, nothing summed, so averaging does not apply; the skin's spacing is the skin thread's).

**Code.** `library/school.py`: `AVG=1` makes every training batch run the part at a new density (m in 0.5, .75, 1, 2, 3; copies
jittered 0.05; links divided by m) through `density.DenseStrip`; rollouts (leg DAgger) and tests use the plain `port.Strip`, which at
m = 1 is exactly the averaged rule, so new parts drop into `compose.py` unchanged. Saved as `<job><ver>_avg_s<seed>`. New
`school_wave` + `wave_score` (reproduces the shelf's wave scores: wave_body_s1 alone_12 followed 1.0, amp .998).
`library/density.py`: DenseStrip gets zeros() and noise like port.Strip.

**Swap rule (coordinator's brief).** A new part replaces the old on the shelf only if it matches or beats the old on the old part's own
bar and test (seed-for-seed is not meaningful; compare the ready count and the score range), and then the old one is marked superseded,
not deleted. Density tests for old and new: m = 0.5, 2, 3 and m = 1 with jitter 0.05, links averaged (`library/avg_eval.py`).

**Predictions.**
1. Ready counts at the trained density: equal or better for relay, nangle, angle, wave (easy, smooth jobs); seek a little worse (RMSE up by
   ~.01-.02, the density noise costs precision); leg unchanged at low (1 of 3 or fewer: its trouble is DAgger, not density).
2. At 2x and 3x the new parts keep within 1.5x of their own m = 1 score in most seeds; old parts do not (as in 15:09).
3. 0.5x stays the weak point for all.
4. Training takes ~1.5-2x as long as before (bigger volumes in some batches).
