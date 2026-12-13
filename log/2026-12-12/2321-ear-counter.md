## 2026-12-12 23:21 — The ear remembers the old direction

[Prediction](2320-ear-counter-prediction.md) · run python cog/doppler_counter.py from root. [Fixed spectral replay](../../cog/doppler_counter.py), three balanced batches of 256 at ±1 m/s with noise seeds 4201–4203, each replayed through all three frozen twoway parts at 1×, 16 slices, standard probe and midpoint threshold. Each batch also changes placement seed. The broad School 4 ear and a known-call template comparison supply the tick sign. Only accumulation comes from the volume. Exact zero ties score half.

| Observation | Current sample % | Exact tally % | Counter % across batches |
|---|---:|---:|---:|
| First | 75.7 | 75.7 | 75.1 s1/s2, 50.0 s3 |
| Seventh | 73.9 | 92.5 | 92.4 all |
| First after reversal | 75.9 | 12.7 | 12.5 all |
| Seventh after reversal | 76.6 | 49.5 | 48.7 all |

The seventh observation beat the first in all nine runs. Midpoint readout on s3 needs checking for single ticks. The reversal cost survives exact addition, so first test finite memory. Try the relay as a short one-way tape of recent votes, watching how quickly the old direction leaves the tail. No reset cue from the simulator. No live steering or self-motion compensation.
