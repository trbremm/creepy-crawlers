## 2026-12-13 00:05 — Pascal director confirms late response under two factors


[Prediction](0003-pascal-director-prediction-for-the-frozen.md) held. Ran python -B -S -m volumes.pascal_wave --window 384 --out volumes/results/pascal_wave32.json. Omit --out for replay. [Scorer](../../volumes/pascal_wave.py), [signed traces](../../volumes/results/pascal_wave32.json). [Full-history runner](../../volumes/pascal_natural.py) now accepts the switch schedule. Same four known fixed root pulses and relay_avg_s3, six factors of 0.9025540027354295 and thirteen of 0.8669169354481738. First arrivals matched prior switch within 1e-10, quiet and incoming histories identical to reference. The worst waveform difference sums absolute changes in paired site responses and divides by the reference global peak.

| Pulse and onset | Late peak lag original to switch | Late peak change | Worst waveform difference | All sign disagreements |
|---|---|---:|---:|---:|
| 1/32 at 0 | 160 to 158 | +0.614% | 1.310% | 0 |
| 3/8 at 0 | 162 to 162 | +1.833% | 2.722% | 9 |
| 1/32 at 8 | 154 to 154 | +2.241% | 3.183% | 0 |
| 3/8 at 8 | 156 to 154 | +1.600% | 3.829% | 15 |

Global peaks remained at lag zero for both onset-zero cases, changes +0.566% and +1.829%. All sign disagreements occurred where reference signed total was below 5% of peak in magnitude. Delayed 3/8 switch totals at lags 153-157 were -0.516, +2.679, -0.533, +2.678, -0.552. The shift of two ticks nearly tied. Independent sitewise maxima recomputed the full waveform distances within 1e-12. No live or general substitution claim. The [odd-lag swap](0004-pascal-director-prediction-for-removing.md) tests why the late pattern appears.
