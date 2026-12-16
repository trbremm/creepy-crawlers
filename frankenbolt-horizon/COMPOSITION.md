# Can two memories predict an event that never occurred together?

[Prediction](../log/2026-12-16/0000-horizon-composition.md) · [Mendel](../mendel/composition.py) · [Tissue](../volumes/composition.py) · [Twin](../pandora/composition.mjs) · [School](../pandora/composition.py) · [Results](slip/results.json) · [All trials](slip/trials.json)

In the first world the ball felt a downward component of −.01746 m/s² from the surface alone. A possible movement from rest gave +.03493. Would the motion reverse the sign? The mixed local tissue forecast +.00724. The twin gave +.01747. Nobody wrote this combination into memory.

## What was given

Twelve fresh seeds 101–112 vary motor lag, the angle of a sustained lateral force and the founder's noisy warmup. After 100 rolling ticks the live volumetric stem supplies the movement and Horizon supplies its two first fork actions. The bench holds each option for 100 ms in separate clean twin resets. It also measures four force histories (six 20 ms acceleration samples, then the same 100 ms horizon with zero motor). Three shuffled passes over these six isolated experiences deform a fresh oriented tissue on the sensory face. No combined outcomes reach the learner. Copy only resting deformation into a fresh volume, cue it with both the sensory history and proposed motor, and compare its output with a separate twin reset under both influences. These are isolated forecasts. The warmup organism does not choose which memory to retrieve or learn the mixed outcome.

Each founder has 1,024 contacts and 48 site projections. Joint contacts see the full cue. Local contacts see either sensation or movement, centered on silence and normalized per neighbourhood. The local design supplies separability and superposition in the shared projection. Locality, centering and normalization changed together. Widths are broad, fivefold frequency, or an even mixture. The shift control cycles the six stored outcomes while keeping the addresses. Simple addition uses the two exact measured outcomes as an external reference.

## Held-out acceleration error in m/s²

| Supplier | Ordinary traction | Limited traction |
|---|---:|---:|
| Drift alone | .03562 | .02263 |
| Motor alone | .04484 | .07030 |
| Joint mixed | .04436 | .04715 |
| Local broad | .01391 | .03053 |
| Local fine | .01466 | .02927 |
| Local mixed | .01429 | .02914 |
| Local mixed with shifted bindings | .06722 | .08612 |
| Exact addition | < 1e−14 | .02205 |

At traction 2.4 the mixed local volume beat both single effects on 96/96 combinations. The broad local volume had the lowest pooled tissue error. There is no evidence for a special mixed-scale advantage. At .07 all 96 combinations departed from addition by more than 1e−8. The mixed volume beat both single effects on 57/96 trials yet lost to drift alone on mean squared error in all 12 worlds. Eight trials share each world. The tissue can recombine under a supplied factorization. It has not discovered a new interaction law.

Repeated four-tick stem copies changed requests for 192/192 injected predictions versus a cut, median .00584 mm/s at tick four. Restoring reproduced the original. This is a sensitivity probe with fixed input and zero intervening motor copies. No improvement in travel follows from it.

## Failed starts and replay

[Idle warmup](composition/results.json) produced tiny movements after 12 disconnected ticks. Drift alone beat every tissue. [Rolling warmup](rolling/results.json) restored a meaningful motor contribution. Traction .15 still reproduced ordinary outcomes exactly. The final .07 stress test uses the same worlds. The ordinary arm repeats across the two rolling runs. The idle stem probe measures one tick, the later probes four.

    python -m pandora verify frankenbolt-horizon/composition
    python -m pandora verify frankenbolt-horizon/rolling
    python -m pandora verify frankenbolt-horizon/slip

Fresh runs use Pandora grow with request "Run the next experiment", body Frankenbolt and tests composition, composition_roll or composition_slip. No physical deployment. The next question is whether a small number of lived combinations can teach a residual correction that transfers to untouched angles without erasing ordinary superposition.
