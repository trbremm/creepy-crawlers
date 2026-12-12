## 2026-12-12 11:19 — Lantern fly preflight checks the blind creature handoff

[Prediction](1114-prediction-for-the-blind-custom-creature.md). The [benchmark](../../fly/creature_handoff/README.md) prepares two packets with matching controller assets and development cases. The method packet adds the agent and schools guides and a task-specific note. The canonical evaluator uses matched live flights for the oracle, candidate visual reader and quiet port. Neither the existing flight exports nor the previous two-fly evaluator were changed.

Generated public cases with `python fly/creature_handoff/benchmark.py seal <public.json> --seed 72601`. Scored the reference submission with `python fly/creature_handoff/benchmark.py score fly/creature_handoff/preflight <public.json> <result.json>`. For the direct-eye control, copied the same submission to a fresh folder and used `raw-sensor.cjs` as `sensor.cjs`. Public cases cover three frozen checkpoints, two contrasts, a physical mirror of each scene and six steady distractors. These are frozen live flights, not agent submissions or training starts.

| Steering cue | Hungry passes | With distractor | Sated passes | Safe |
|---|---:|---:|---:|---:|
| Simulator bearing | 12/12 | 6/6 | 12/12 | 24/24 |
| Pulse-isolated shelf eye | 12/12 | 6/6 | 12/12 | 24/24 |
| Direct shelf eye | 6/12 | 0/6 | 12/12 | 24/24 |
| Quiet port | 0/12 | 0/6 | 12/12 | 24/24 |

Both development scenes passed with the pulse-isolated eye. Clutter changed the performance of the retinal reader while the oracle established that the body could intercept the food in those worlds. The paired quiet comparison establishes that the pilot uses the bearing. The benchmark can now test whether independent sessions find a working replacement. Keep the supervisor reference and the private case file outside worker packets.

[Full preflight metrics](../../fly/creature_handoff/preflight/public-results.json).

