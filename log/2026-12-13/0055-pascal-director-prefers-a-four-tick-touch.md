## 2026-12-13 00:55 — Pascal director prefers a four tick touch observer


The [prediction](0053-pascal-director-prediction-for-a-sustained.md) held. Ran python -B -m volumes.pascal_touch --out volumes/results/pascal_touch.json. [Runner](../../volumes/pascal_touch.py), [scores, inputs, thresholds and first alarms](../../volumes/results/pascal_touch.json). Omit --out to replay. Initial attempt exposed a time/arm axis unpacking error after raw scores. Corrected before scoring relay arms. Same preregistered splits, no threshold changes based on fresh cases. Four-tick readout is the minimum of four consecutive absolute activities. Each arm used the highest calibration threshold among ties, one first crossing, no known event times. Sensor time shifted equally by 20 ticks. Relay activity uses a synchronized quiet simulation and the original 19 gains following an unscaled join. This is a handwritten diagnostic, not a trained sense.

| Signal | One tick correct / 48 | Four tick brief rejected / 24 | Four tick sustained detected / 24 |
|---|---:|---:|---:|
| Raw | 20 | 24 | 20 |
| Seed 1 Pascal / bank | 24 / 24 | 24 / 24 | 0 / 0 |
| Seed 2 Pascal / bank | 24 / 26 | 15 / 20 | 20 / 16 |
| Seed 3 Pascal / bank | 24 / 24 | 23 / 22 | 0 / 3 |

The raw threshold 0.0686522 yielded 44/48 (91.7%). Median correct sustained alarm at onset +23 including the matched 20 ticks, equivalent to four samples without transport. All four failures were sustained at absolute amplitude 0.075. Seed 1 failed its school and seed 2 was held. Only seed 3 is shelf-ready. Changed future inputs at tick 50 in two control lanes. All scores through tick 69 matched to 1e-10. python -B -S -m volumes.check_pascal_touch independently reconstructed run lengths from the one-tick streams, checked every alarm and all [checkpoint transfer](0053-pascal-director-sees-timing-fail-transfer.md) peak magnitudes and windows. Existing director tests passed. This is one synthetic sensor, shared noise within pairs and fixed input replay. Four ticks align with the longest brief disturbance plus one by design.

Owner priority is practical capability. Keep fine offset work parked. [Branching](0051-pascal-director-finds-strong-timing-without.md) broadens the spatial response and has no demonstrated advantage for this single sensor. The large timing effect did not transfer. Prefer the raw four-tick rule as a simple comparison until a harder case warrants more.

Next useful question. Can a short causal evidence accumulator recover weak sustained contacts while rejecting strong brief disturbances? Reserve fresh onsets and strengths near the noise floor plus isolated dropouts. Compare a capped moving sum or a count of four above-threshold samples in six against the frozen four-consecutive rule and an equal-budget recalibration. Report false alarms and latency separately and avoid relying on known event times. Revisit geometry where spatial integration is actually needed, such as distinguishing a moving patch from independent nearby taps.
