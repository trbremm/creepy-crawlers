# First live BOLT packet-to-motor circuit

The [predictions](1632-bolt-live-brain-pre-run.md) partly held. We closed the loop on the twin with the frozen motor volume and compiled traction circuit. The reflex cut peak slip and simulated mechanical work on slick ground. The integrated controller failed the noisy goal-settling test, including on firm ground.

```text
Timestamped packets → local motion estimate → frozen motor volume → requested raw pair
                  ↘ aligned encoder and IMU speeds → compiled traction gain ↗
                        freshness / invalid request → zero-power authority
                                  signed raw pair → delayed plant
```

[The brain](../../sphero/bolt-brain.mjs) receives only packets and a goal relative to the stationary starting aim. The simulator holds the true pose, traction and motor response. Its evaluator records truth separately. The motor volume proposes the signed left/right powers. The compiled capacitor/latch circuit owns its evidence and exposes the current gain and a historical event on separate outputs. Only the current gain can reduce the motor request. The transport boundary can send zero on missing fresh data or an invalid request. Place memory remains an on-demand forecast input in its separate experiment. It has no motor authority.

## What passed and failed

The bench ran 144 paired trials over four scenarios, three noisy sensor seeds (11, 23, 47), three frozen motor seeds (11, 29, 47), and two outgoing delays (40 and 120 ms). It added 18 clean firm-floor controls. Clean packets repeat across sensor seeds for each motor seed and delay. All runs used the same target and start, with 3.6 s to settle. No walls were hit.

| Test | Result |
|---|---|
| Constant slick ground | Mean peak slip fell from 0.426 to 0.389 m/s and mean simulated positive motor work fell from 0.234 to 0.152 J (35% lower). The reflex intervened in 18/18 runs, with 38 activations in total. Both arms settled 0/18. |
| Noisy firm ground | The reflex intervened in 12/18 runs even though the simulator registered no slip. Both arms settled 0/18. Mean pose error reached 30 cm in both arms. |
| Clean firm-ground control | The timestamp-matched pose estimate was effectively exact. Mean final target error was 5.8 cm versus 14.9 cm in the noisy firm-floor control. Only 6/18 settled. This separates a large sensing failure from a remaining motor or timing limitation. |
| Return to firm ground | In 13/18 reflex runs an intervention occurred during the slick phase and the gain was already back to full when grip returned, with the historical event still visible. The test did not establish recovery latency for a reflex still active at the floor change. |
| One missing accelerometer packet | The observer stalled and all 36 runs issued zero at tick 35, five ticks after the dropped delivery. Zero reached the simulated actuator after the configured 2 or 6 more ticks. Later packets did not restart the episode. An invalid motor output also latched zero in a separate check. |

The live compiler socket passed its ten-tick trace, including an old packet, a held event after current evidence clears, and reset. Exact Python, stepped JavaScript and emitted JavaScript agreed. All 10 compiler unit tests, 31 sensory replay cases and 30 original sensor-bench runs passed.

## Pain points and handwritten parts to replace

| Priority | What is handwritten today | Replacement experiment |
|---|---|---|
| 1. Motion estimate | The observer integrates gyroscope and accelerometer readings from a known stationary origin. Small attitude and acceleration errors accumulate into a large position error. One missing required sample blocks the current observer. | School a short-window motion estimator with bias, tilt and packet gaps varied independently. Test its pose and confidence before connecting it to the motor. Try the phase-marked seam and nested buffer for freshness and bounded alignment. Use the same clean/noisy traces as controls. |
| 2. Traction reflex | A 200 mm/s disagreement threshold, three fresh hits and a fixed 35% power gain are reference rules. The two exact shelf parts implement counting and holding. Firm-floor false triggers and repeated activations show why the comparator and release need separate exams. | School the comparison and recovery response independently, then freeze and compose them. Check firm-floor false triggers, brief slip, restored grip, repeated cutting, and work. Use the field arrow adder for the vector difference once its compiler adapter is available. |
| 3. Timing and arrival | The motor volume receives a fixed delay estimate and the most recent aligned pose. The route lacks a live prediction to command arrival. Even clean sensing only settled 6/18 within this test. | Plug the existing lag forecast into the same pose port using issued commands and measured observation/actuation times. Check clean arrival first, then noisy arrival, and freeze the motor weights while comparing. |
| Hardware boundary | Rate, timestamp origin and motor scaling are adapter settings. The twin models a two-power actuator and a queue. | Map the signed pair to the documented raw motor interface, measure stabilization-off behavior, sensor channels and command latency, and establish what happens when the connection drops. Keep command validation and the zero-power fault rule at the transport boundary. |

The manufacturer documents direct left/right motor commands and a stabilization setting. The twin exercises the interface we intend to own. Command authority, telemetry access and stop behavior on the physical BOLT still need measurement. [Raw motor SDK](https://sdk.sphero.com/documentation/sdk-documents) · [BOLT raw motor and stabilization lesson](https://edu.sphero.com/cwists/preview/67204x)

## Reproduce

From the repository root with Node and Python:

```sh
node volumes/bolt-compiled-senses.cjs build-live bolt-live.json
python volumes/engine.py bolt-live.json --prune-dead --out bolt-live-compiled.json --emit-js bolt-live-emitted.mjs
node volumes/engine.mjs bolt-live-compiled.json
node sphero/check-bolt-brain.mjs bolt-live-compiled.json bolt-live-traces.json
```

The [raw archive](../../sphero/results/bolt-live-brain-2026-12-11.json.gz) includes the typed descriptor, compiled schedule, emitted program and all 162 traces with packets, requested and applied power, reflex state and evaluation truth.
