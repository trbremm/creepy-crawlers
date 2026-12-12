## Sensed motion and weaker recall

Prediction before running. Recall can set the initial forecast. Halfway through a matched stroke, use measured travel as the current state and integrate two signals about the remaining travel. Give the local velocity estimate 90% and recalled distance 10%. Compare holding the original forecast, equal weights and sensing alone on the same strokes. Expect weak recall to reduce the first changed-place error relative to holding the original forecast and equal weighting. Sensing alone might still be stronger when recall is wrong. The 90/10 ratio is fixed for this reference test.

Replayed 324 strokes across the existing three layouts and four recall policies. The sensed state was identical across every matched stroke, and every revised estimate used it as the starting point. Ratios affect only the unobserved remainder. When no fact is recalled the revision uses sensed motion alone.

| Recent recall | Familiar revisits (12) | First visit after change (3) |
|---|---:|---:|
| Hold original forecast | 0.45 mm | 19.57 mm |
| Sense alone | 6.53 mm | 5.25 mm |
| Equal weighting | 3.23 mm | 10.62 mm |
| Weak recall, 10% | 5.87 mm | 4.09 mm |

A new sensed state cut error on the changed floor. The 10% prior kept little influence from the old fact. Its narrow advantage over senses alone came from partial cancellation of the constant-velocity extrapolation error in these three trials. Familiar revisits show the trade-off: the earlier forecast was already accurate and the crude velocity extrapolation discarded useful knowledge about the future. Mid-stroke position and velocity are exact simulator readings. A real observer would add timing, noise and missing data.

No tuning was done on these outcomes. The [interactive probe](../../docs/bolt/place-memory.html) shows both forecasts after a visit. [Raw traces](../../volumes/results/senses-and-place-recall-2026-12-11.json.gz).
