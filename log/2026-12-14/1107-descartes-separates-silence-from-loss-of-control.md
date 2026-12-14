## 2026-12-14 11:07 — Descartes separates silence from loss of control


Timing versus readout. The old optimistic question from reader.ask failed twice. First hold learned weights fixed and sweep thresholds .5,.7,.8,.85,.9,.95,.97. Predict .9 restores kept calls but may add cut alarms. Also clamp fitted change to zero at .9 as a test of stale evidence. Old bar from 11:05 applies. Use original 256 as development only. Prefer highest passing threshold shared across seeds, or .9 as diagnostic if none pass. Test whether a command chosen for expected information could help if silence remains. Save in descartes/thresholds.json.

[Threshold sweep](../../descartes/thresholds.json), python -m descartes.thresholds. Only .90 passed on every start. Median 9, kept 254, switched 256, cut alarms 7,8,6. At .5 only five ticks but 62 to 70 false calls. At zero hazard no switches were identified in time. Extreme posterior rounding to one may contribute to this failure, so include a stable log odds control. Freeze .9. Compare informative action with random, keeping a yoked sequence to isolate the need for feedback.
