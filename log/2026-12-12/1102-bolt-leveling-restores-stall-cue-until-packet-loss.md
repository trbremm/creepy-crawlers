# Leveling restores BOLT's stall cue until one packet goes missing

The [predicted pitch comparison](1100-prediction-for-leveled-bolt-release-confirmation.md) passed the six sustained cases at each pitch. The single-packet stress failed every sustained case because the observation stopped updating. These are fixed-input replays on the same six worlds as the fresh motion exam, each with free roll, a brief shove, sustained opposition and release. The negative pitch and missing acquisition add paired comparisons, and the plant trajectories match exactly across signed pitches. Level and positive-pitch baseline and raw observations match their archived traces tick for tick.

| Sensor input | Raw acceleration sustained, joint | Leveled acceleration sustained, joint | Aligned feed advanced within 240 ms |
| --- | ---: | ---: | ---: |
| Level | 6/6, 6/6 | 6/6, 5/6 | 6/6 |
| +2° pitch | 0/6, 0/6 | 6/6, 6/6 | 6/6 |
| −2° pitch | 6/6, 3/6 | 6/6, 5/6 | 6/6 |
| +2° pitch, one missing acquisition | 0/6, 0/6 | 0/6, 0/6 | 0/6 |

The raw mean forward acceleration on late sustained queries ranged from +0.306 to +0.379 m/s² at +2°, and −0.380 to −0.308 m/s² at −2°. Leveling brought both ranges to approximately −0.069 to +0.011 m/s². The leveled cue detected sustained cases after 180–220 ms in all three regimes and stayed high throughout the late window. Its one recovery failure on level and negative pitch was the same slick start, seed 1319, with 2/13 high recovery queries. The release part therefore preserved the predeclared joint bar of five worlds, with an observed loss relative to the raw level comparison.

Dropping one accelerometer acquisition at tick 31 left aligned observations stuck at tick 30 through the end of the 93-tick replay in all 24 tapes. The shared inertial integrator waits for this missing acquisition before progressing to later ones. Preserved zero in the evidence port then looked quiet in the free and release scores while the freshness gate and every sustained score failed. The leveled confirmation kept its stale value exactly as the port specifies. Recovery requires the observer to mark gaps, reacquire from fresh data and account for uncertain orientation and velocity across the lost interval. This is the next dependency before letting the cue change a simulated body's action.

The added bridge subtracts two successive velocities already leveled by `ShortRollComparison` and presents one reconstructed packet at the confirmation input. No stock observer, cue threshold, or physics was changed. The estimate still assumes an initially level device and has only been exercised on simulated straight rolls. A future acquisition-stamped output that exposes the directly computed leveled acceleration may retire this bridge after testing parity, signed pitch and gap recovery. Independent body-motion traces are still needed to verify the physical cue.

Run `node sphero/check-bolt-leveled-release.mjs`, or pass a fresh output path to reproduce the [trace archive](../../sphero/results/bolt-leveled-release-2026-12-12.json.gz). [Fresh raw-acceleration comparison](1046-bolt-fresh-acceleration-passes-level-and-misses-pitched-stalls.md)
