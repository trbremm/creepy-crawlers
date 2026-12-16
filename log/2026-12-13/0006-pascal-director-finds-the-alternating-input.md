## 2026-12-13 00:06 — Pascal director finds the alternating input sustains late peaks


[Prediction](0004-pascal-director-prediction-for-removing.md) held. Ran python -B -S -m volumes.pascal_phase --window 384 --out volumes/results/pascal_phase32.json. Omit --out for replay. [Intervention](../../volumes/pascal_phase.py), [signed traces](../../volumes/results/pascal_phase32.json). Frozen relay_avg_s3, original 19 factors, 8 quiet ticks. Exchanging the two trials at every odd lag at row 12 preserved the per-site mean and absolute half difference exactly. First arrivals through row 32 stayed within 1e-10. Replayed unchanged row 12 signed inputs through the same transport function for all four signed runs. Maximum deviation from natural384_32.json across all sites and ticks was zero.

| Pulse | Late peak original | Late peak after exchange | Retained | New global maximum and lag |
|---|---:|---:|---:|---|
| 1/32 | 1.523710 | 0.002492 | 0.164% | 0.032999 at 20 |
| 3/8 | 2.636330 | 0.015658 | 0.594% | 0.132628 at 6 |

Late window 96-256. After exchange the largest remaining response there was at its left edge. Absolute alternating sum of signed totals fell from 61.083 to 0.0182 and 156.607 to 0.0674. The incoming magnitude sequence alone did not reproduce the large late response. The intervention also changes signed sums and temporal correlations, so it cannot isolate a specific frequency preference. No body, training or deployed operation.

Next Pascal decision. Does the relay need a long alternating sequence, or do a few early ticks launch the late peak? Preserve the natural alternating sign through the first 8, 32 or 96 ticks at row 12, then exchange only subsequent odd lags. Compare late response with both untouched and all-odd-exchanged histories in the same two delayed cases. Keep the original schedule and full 384-tick window.
