# Flexible tree in the T1 rolling twin

[Prediction](../log/2026-12-16/0000-t1-tree.md) | [Results](results.json) | [Pulse replay](probe.json)

Nine noisy 30-second simulations used the Mendel-validated imagination founder with a frozen hyperbolic router. T1 sensed acceleration and inferred velocity. Every half second it imagined 25 steps, routed the final acceleration direction through 127 forks and fed the decoded vector back to the stem on the next tick. The first routing event had zero magnitude. Hinge rest angles could shift in the plastic arm. The elastic arm could bend without retaining a new rest angle. The cut arm ran the plastic tree with its return disconnected.

| Seed | Plastic travel mm | Elastic travel mm | Cut travel mm | Plastic drop times s |
|---|---:|---:|---:|---|
| 11 | 173.377 | 173.358 | 171.101 | 22 |
| 29 | 228.261 | 228.269 | 242.910 | 28 |
| 47 | 139.434 | 139.910 | 140.080 | 20.5, 22.5, 26 |

All 180 elastic routes arrived. The largest simultaneous plastic versus elastic position separation was 0.292 mm. Motor differences began before the first losses. The effect of retaining bends was small in these trials.

For each loss, replay the plastic forecasts through elastic hinges and restore only that return to a copy of the plastic brain. Hold recorded sensations and motor copies fixed for 25 ticks. Each restoration changed the request two ticks after routing, 40 ms. This isolates an effect on motor output. It does not establish improved prediction, a learned preference or a benefit to movement.

The hive was disconnected. Midpoint state reload checks passed and all nine traces replayed exactly. Cut traces matched the earlier imagination runs. No hardware was used.

From the repository root, reproduce with a fresh output directory or verify the saved runs.

    python -m pandora grow "Run it in t1" --body Frankenbolt --test tree_t1 --out frankenbolt-tree-fresh
    python -m pandora verify frankenbolt-tree
    python -m pandora.tree_probe

## Physical BOLT

Owner request "Also run the physical BOLT. He is in the shoebox and safe"

[Passive capture](passive.jsonl) and [physical trial](physical.jsonl). Pandora worker tree_bolt.mjs ran the same validated board on the PC with the hive disconnected. One step per fresh packet, measured elapsed time for integration, nominal 100 ms per imagined step. Provisional tilt and yaw correction of the accelerometer. Device velocity used for safety and measurement only. The SDK roll interface includes onboard stabilization.

At 4.10 V off charge, after a quiet baseline, packet 25 routed the first nonzero forecast to leaf 99. Three powered commands at level 1 went out at 148, 129 and 178 degrees. After 0.325 s from first send, packet 30 reported 145.2 mm/s and an undecoded collision notification. The 120 mm/s speed gate stopped the window. Last four settling readings were 2.2, 7.1, 6.5 and 5.2 mm/s.

Replaying all 30 decisions with recorded acceleration, time and delivered motor copies reproduced every request. Removing the tree return alone in replay gave 169, 127 and 178 degrees. This isolates a feedback effect on the commands. Only one nonzero pulse arrived, so the trial cannot separate plastic from elastic routing or establish a preferred direction. No measured path or confirmed wall contact.
