## 2026-12-12 23:30 — Seven slices can remember an eighth vote

[Prediction](2328-rolling-ear-prediction.md) held. From root run python cog/doppler_roll.py then python cog/doppler_history.py. [Replay](../../cog/doppler_roll.py) · [scores](../../cog/doppler_roll.json) · [history probe](../../cog/doppler_history.py) · [paired signs](../../cog/doppler_history.json).

Fixed synthetic spectral replay, same broad ear, known-call template and first 14 observations as the [counter](2321-ear-counter.md). Three noise batches × 256 balanced trials each shared across three frozen twoway checkpoints at 1×. Each vote writes +0.8, zero or −0.8 to the head. Every observation steps forward. Read sign of mean interior x, ties half. No timing cue, simulator reset, or exact tally enters the tape. One slice is one observation in the ideal register. No physical sample period set.

| Slices | Steady % | Seventh after original reversal % | First above 50% after full reversal s1/s2/s3 | Exact window crossing |
|---|---:|---:|---|---:|
| 1 | 76.53 | 76.91 | 1/1/1 | 1 |
| 3 | 86.92 | 84.72 | 3/2/3 | 2 |
| 5 | 91.09 | 88.72 | 4/3/4 | 3 |
| 7 | 93.51 | 88.15 | 5/4/5 | 4 |
| 11 | 95.62 | 60.07 | 7/7/7 | 6 |
| 15 | 96.60 | 40.97 | 9/9/10 | 8 |

Steady averages ticks 29–35. Reverse after ticks 7 and 35. Percentages average the three checkpoints on shared inputs. Crossings use pooled trial accuracy per checkpoint. At tick 14 the earlier cumulative counter scored 48.7%. Seven slices recovered to 86.8/91.0/86.6%. The early cost matters too. Across the first seven ticks after the second reversal seven slices averaged 46.7%, five averaged 59.5%.

Follow-up on the lag. Give seven positive or seven negative votes then the same seven votes in both histories. Exhaust all 128 binary endings. An exact window forgets the prefix. The two histories still yield different signs for 44/4/58 endings in s1/s2/s3. For s1 try ---+++- after each prefix. Mean x is +0.020 or −0.237. Repeat each ending once more and sign differences first vanish across all pairs at shared tick 9/8/10 respectively. This tests sign only and includes near-zero decisions.

Five slices look useful for a frequently reversing source. Next compare three and five at varied reversal intervals and include s2 as the closest seven-slice control. The length trades steady accuracy for delay. The learned dynamics also matter. No claim about live hearing or steering.
