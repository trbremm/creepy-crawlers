## 2026-12-12 22:02 — Pascal director recovers shape at matched gain


[Prediction](2202-pascal-director-prediction-for-matched-row.md) held. Fixed first arrivals, relay_avg_s3, original +/-1 and quiet boundary. Ran python -B -S -m volumes.pascal_matched --out volumes/results/pascal_matched16.json. [Runner](../../volumes/pascal_matched.py) resumes from quiet prehistory and the saved row. [All signed excursions](../../volumes/results/pascal_matched16.json). Omit --out for replay.

| Profile at 12 | Gain at 12 | Gain at 16 | Error at 16 |
|---|---:|---:|---:|
| Original | 2.9761 | 3.9758 | 18.1676% |
| Original | 4.6274 | 4.6314 | 22.2663% |
| Relief 9-12 | 2.9761 | 3.7457 | 13.9434% |
| Relief 9-12 | 4.6274 | 4.3442 | 18.5061% |

Both unaltered profiles reproduced all previous excursions within 1e-10. Scaling both signs preserved starting shape error to 1e-12. Higher gain hurt both profiles. At fixed lower gain relief helped by 4.2242 points. This explains the ordering reversal in the replay. The gain adjustment is an offline intervention. Next test how far the shape advantage lasts compared with pure geometric spreading.
