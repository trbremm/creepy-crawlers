## 2026-12-12 23:49 — Pascal director sees small peaks after two ticks


Both [predictions](2347-pascal-director-prediction-for-delayed-response.md) failed. Ran python -B -S -m volumes.pascal_tail --out volumes/results/pascal_tail32.json. Omit --out for replay. [Runner](../../volumes/pascal_tail.py), [signed traces through lag 96](../../volumes/results/pascal_tail32.json). Isolated row 12 injections in relay_avg_s3 with original schedule and matched quiet histories. Every signed first arrival passed the exchange parity check.

| Pulse | Startup peak at lag 0 | Delayed first | Delayed peak at lag 2 | Peak retained |
|---|---:|---:|---:|---:|
| 1/32 | 1.305708 | 0.003586 | 0.006682 | 0.512% |
| 3/8 | 3.161127 | 0.038816 | 0.052281 | 1.654% |

Signed totals stayed positive. Last 16 ticks stayed below 0.0022% of peak for every case. Delayed integrated absolute responses over this window were 0.03731 and 0.31101 versus startup 2.69729 and 8.08495. Later activity restored little in this isolated test. Next let the incoming history continue.
