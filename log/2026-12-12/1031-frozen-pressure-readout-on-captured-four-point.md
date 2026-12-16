## 2026-12-12 10:31 — Frozen pressure readout on captured four-point toddler loads

Ran `python biped/toddler_captured_pressure_replay.py biped/results/toddler_four_support_20261212.json biped/results/toddler_four_preload_20261212.json --out biped/results/toddler_captured_pressure_20261212.json` against the [prediction](1029-prediction-for-frozen-pressure-fields-on.md). The 36 captured trials supplied 18 physical mirror pairs and 62 whole-pair unload events. This was fixed replay of simulator normal forces taken during live body runs. The participant was a frozen shelf pressure join. It did not receive data from exposed sole or palm sensors or act in the live rig.

At input gain 1, all 36 checkpoint-placement-density draws got the lateral sign right whenever true absolute imbalance reached .10 body weights (BW). No draw reported an unloaded pair on a scored tick where the delayed reference total still exceeded the support threshold. Straight and double seam matched exactly across the captured samples. The raw physical pair readings supplied zero 90th-percentile mirror error on both components. The oriented output preserved both components approximately.

| Density | Median RMSE in BW (imbalance / total) | Median 90th-percentile mirror error in BW (imbalance / total) | Median unloads within 60 ms |
|---|---:|---:|---:|
| ½× | .0147 / .0247 | .0349 / .0206 | 61/62 |
| 1× | .0151 / .0077 | .0571 / .0069 | 61/62 |
| 2× | .0084 / .0080 | .0303 / .0057 | 62/62 |
| 3× | .0128 / .0069 | .0491 / .0026 | 59/62 |

The unit-gain arm met the full prediction. The worst draw detected 54/62 events on time. Eight of 21,744 patch samples clipped at gain 1, all at the front. Maximum patch reading was .50832 BW at the front and .29033 BW at the rear. Half gain avoided those eight clips and raised the median 1×–3× errors from .0116/.0072 BW to .0123/.0105 BW on imbalance/total. The median event count remained 61/62. Keep the original gain as the reference for this rig. A physical patch still has to support the range and latency with its own local measurements.

The separate pair arrows now have a replay baseline for palm/sole loads on unstable postures. The next comparison is on the different rear support contacts and the preloaded longer hold, followed by matched intended shifts and perturbations once the body can stay on the designated contacts. The replay contains no observations of a recover-support urge or of recovery. [Raw metrics and example arrows](../../biped/results/toddler_captured_pressure_20261212.json) · [Port design](../../biped/TODDLER_SUPPORT.md).
