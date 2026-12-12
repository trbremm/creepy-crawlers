# Fresh BOLT acceleration confirmation passes level rolls and misses tilted stalls

The frozen observer passed all six fresh level sets and failed all six when the sensor frame pitched forward by 0.035 radians (about 2°). The two regimes produced exactly the same plant positions, velocities and applied commands in each matched run. Only the simulated mounting pitch changed the accelerometer and gyro. All fresh aligned samples arrived at 60 ms acquisition age. See the [pre-run gates](1044-prediction-for-fresh-bolt-motion-cues.md) and the [archive result that motivated this holdout](1057-bolt-acceleration-clears-replayed-releases.md).

| Conditions and filter | Free quiet | Brief quiet | Sustained detected | Release clear | All gates |
| --- | ---: | ---: | ---: | ---: | ---: |
| Level, directional baseline | 6/6 | 3/6 | 6/6 | 3/6 | 3/6 |
| Level, with raw acceleration confirmation | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| Pitched, directional baseline | 6/6 | 3/6 | 6/6 | 3/6 | 3/6 |
| Pitched, with raw acceleration confirmation | 6/6 | 6/6 | 0/6 | 6/6 | 0/6 |

With level telemetry, sustained cases crossed in 180–220 ms and stayed high for all 17 late queries per case, whether the confirmation was present or absent. On slick floors the baseline was high for 8–10 of 30 brief queries per case and all 13 recovery queries. The raw candidate cleared enough to pass each of those gates. With pitched telemetry the baseline retained those sustained detections at the same latencies, while confirmation suppressed every late sustained query and the cue never crossed high after onset. Forward speed projected on the original roll axis during those late queries was zero to numerical precision (below 1.4e-17 m/s). The three-packet mean of body-frame forward acceleration was −0.037 to 0.035 m/s² while level and 0.306–0.379 m/s² when pitched. The latter clears the frozen 0.10 m/s² threshold even while there is no forward motion.

The level improvement replicated on fresh start positions, headings, powers and noise across both floors. Keep the negative pitch result because it identifies the missing quantity as estimated translation along the intended direction in a gravity-referenced frame. The raw confirm must stay outside the movement path. The next comparison can replace only the body-frame acceleration in the gate with an estimate leveled at acquisition time using delivered gyro history. Keep the threshold and three-sample confirmation fixed, check both signs of pitch and a delayed packet arm, and require both release and sustained opposition to pass. Physical runs still depend on hardware calibration, independently checked axes and telemetry timing.

Reproduce with `node sphero/check-bolt-fresh-motion-cues.mjs`, or supply a fresh output path to write the 48 full matched tapes and observer traces. An independent rerun reproduced the [compressed archive](../../sphero/results/bolt-fresh-motion-cues-2026-12-12.json.gz) byte-for-byte. The archived release comparison also reran unchanged with `node sphero/check-bolt-release-confirmation.mjs`. These are fixed-input replays and neither observer controlled movement.
