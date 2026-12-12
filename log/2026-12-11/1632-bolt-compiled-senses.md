# First compiled BOLT sensory circuit

The [prediction](1632-bolt-compiled-senses-pre-run.md) passed in the current twin. All six slick-floor trials raised a motion-disagreement event at 540 ms of simulated time. The other 24 trials stayed quiet throughout, including the turn, tilt, and magnetic disturbance fixtures. Five fixtures ran with clean and noisy packets at seeds 11, 23 and 47. Clean traces are deterministic. The largest disagreement in the quiet fixtures was 46 mm. The six slick traces reached 677–718 mm.

The encoders report movement that the inertial estimate does not corroborate on the slick floor. After three distinct aligned samples at or above 100 mm apart, the event is held. When a packet is repeated, it adds no evidence. A new sample under threshold clears the evidence count, and an explicit reset clears the held event. All of these cases passed on the same deterministic boundary trace, including a diagonal reading exactly at the threshold. This circuit reports a conflict between senses. The cause of a similar conflict on hardware remains to be determined.

## Parts collected from main

| Shelf part | BOLT role |
|---|---|
| [Exact capacitor](../../volumes/examples/capacitor.json) | Used as a bounded evidence store. Each new high-disagreement sample adds one. A quiet new sample or reset drains it. |
| [Exact latch](../../volumes/examples/latch.json) | Used to keep a sensory event available to a later reflex. It is local event state. Place recall remains a separate read-on-demand input. |
| [Phase-marked receiving seam](0906-a-phase-marked-seam-confirms-fresh-writes-with.md) and [nested buffer](../../volumes/nested_buffer_probe.py) | Candidates for moving packet freshness and alignment out of the host adapter. The current bench takes those from acquisition ticks in its sensor stream. |
| [Field arrow adder and effort cell](../../PARTS.md) | The adder can form an encoder–inertial difference in a shared frame. The effort cell can represent sustained demand separately from the fast event. Either needs a compiler adapter for field shape, frame, density, calibrated scale, tick rate and state. |

The [compiler update](https://github.com/trbremm/creepy-crawlers/commit/750bf560668e4cb0da93ead26ffce6d4ecdb3568) separates typed graph construction from scheduling. The [BOLT descriptor builder](../../volumes/bolt-compiled-senses.cjs) imports the original shelf definitions. Only unit conversion, timestamp alignment and freshness detection run on the host. The distance comparison, evidence accumulation and held event run in the compiled circuit. The threshold and sample count are explicit reference choices. The first compilation includes two exact shelf parts and zero trained weights.

## Reproduce the result

Run from the repository root with Node and Python.

```sh
node volumes/bolt-compiled-senses.cjs build bolt-descriptor.json
python volumes/engine.py bolt-descriptor.json --out bolt-full.json
python volumes/engine.py bolt-descriptor.json --out bolt-pruned.json --prune-dead --emit-js bolt-emitted.mjs
node volumes/bolt-compiled-senses.cjs verify bolt-full.json bolt-pruned.json bolt-emitted.mjs
```

All 10 compiler checks passed. The Python exact runs, JavaScript schedule interpreter and emitted JavaScript matched on all 2,592 ticks across the 31 cases. Scheduling with pruning reduced the graph from 32 operations to 28. The [raw archive](../../volumes/results/bolt-compiled-senses-2026-12-11.json.gz) contains the input descriptor, both schedules and traces, the emitted program, and the per-case result.

This is a replay of the sensor stream from the twin. Closed-loop behavior and hardware calibration remain open. The next comparison can school or calibrate one field part in isolation, substitute it at the matching port with frozen weights, and rerun these same cases to expose any cost in delay or accuracy.
