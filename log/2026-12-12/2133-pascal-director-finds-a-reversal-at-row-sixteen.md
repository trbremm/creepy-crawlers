## 2026-12-12 21:33 — Pascal director finds a reversal at row sixteen


[Prediction](2133-pascal-director-prediction-for-the-final-four.md) held. Ran python -B -S -m volumes.pascal_quarters --out volumes/results/pascal_quarters16.json. Omit --out for a replay. [Runner](../../volumes/pascal_quarters.py) and [all rows](../../volumes/results/pascal_quarters16.json). Frozen relay_avg_s3, first arrivals, +/-1 and quiet boundary, scale factor 128, no learning or body. Paired gain at row 8 was 2.0721 throughout.

| Rows rescaled | Gain 12 | Error 12 | Gain 16 | Error 16 |
|---|---:|---:|---:|---:|
| None | 2.9761 | 13.3988% | 3.9758 | 18.1676% |
| 9-12 | 4.6274 | 5.2455% | 4.3442 | 18.5061% |
| 13-16 | 2.9761 | 13.3988% | 6.6426 | 9.2160% |
| Both | 4.6274 | 5.2455% | 10.3270 | 3.5963% |

Among four-row interventions choose 13-16. Both together still do better. The earlier intervention lost its advantage by row 16. The replay matched the old controls and each shared prefix exactly. An independent check rebuilt targets by successive half splits and summed missing profile mass, matching all 64 errors and paired gains to 1e-12.

Does the reversal disappear if we scale the row 12 excursions after 9-12 relief to the untreated paired gain while keeping the improved shape? Compare with untreated and unadjusted 9-12 relief before attributing the effect to amplitude.
