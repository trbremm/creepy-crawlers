## 2026-12-12 10:40 — Frozen local pressure join braces the live margin kneel

Ran `python biped/toddler_live_pressure_brace_probe.py biped/results/toddler_kneel_margin_20261212.json --out biped/results/toddler_live_pressure_brace_20261212.json` against the [prediction](1039-prediction-for-the-frozen-pressure-join-driving.md). Three fresh mechanical starts and both physical sides each supplied matched quiet and .05 BW shove runs across four arms, for 48 live runs. The three frozen field checkpoints and cloud placements each accompanied one mechanical start. All arms used the same pressure-to-roll gain, posture servo and nominal preload. The shelf arm received only body-local simulated touch, using separate front/rear states and their mirrored copies at 20 ms.

| Cue | Median peak lateral pelvis displacement |
|---|---:|
| Off | 4.434 mm |
| Exact present tick | 3.312 mm |
| Exact one-tick delay | 3.416 mm |
| Frozen pressure join | 3.384 mm |

The shelf join lowered median displacement 23.7% relative to off and was within .032 mm of exact one-tick delay. It beat off in every paired physical start. There was zero shelf input clipping. All arms maintained every designated contact throughout the scoring window and touched no other body part to the floor. Maximum physical mirror error was 4.27e-14 BW for signed local pressure, 7.72e-14 BW for total load and 3.40e-14 rad for the roll target. The shelf arm passed its preregistered bar.

The useful live change here is the replacement of the exact signed pressure cue with a frozen, orientation-preserving field join. The fixture's support pose, preload, and handwritten mapping from pressure to roll still determine what the toddler can do. The small perturbation left all controls on four contacts, so the end point was sway rather than fall recovery. The next bench should ask which cues distinguish a commanded shift from a disturbance and whether the same brace remains helpful during changing support. [Raw traces](../../biped/results/toddler_live_pressure_brace_20261212.json)
