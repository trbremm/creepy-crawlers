## 2026-12-10 22:55 — Dynamic patch load precedes stroke completion

[Fixed protocol](2254-pre-run-dynamic-patch-response-to-an-isolated.md). Cloud command: `python volumes/dynamic_patch_probe.py`. This is a two-mass spring plant driven by a prescribed moving anchor. Material samples interpolate graded displacement between spring endpoints. No reflex decision changes the plant.

| Boundary | Sensor runs | First load tick | First measured travel tick | Median held load (absolute axial strain, ticks 50–59) |
|---|---:|---:|---:|---:|
| Free | 36 | 6 | 16–22 | 0.01433 |
| Distal clamp | 36 | 6 | 16–22 | 0.06570 |
| Persistent jam | 36 | 6 | None | 0.19997 |
| Jam released at tick 35 | 36 | 6 | 44–50 | 0.04391 |

Stroke command begins at tick 5. All 144 runs showed measurable actuator-side load one tick later. The same early load appears in the freely moving and persistently jammed plant, so early load alone cannot confirm a stroke or diagnose a block. Sustained load and subsequent travel distinguish the prescribed conditions. Free travel crossed threshold 11–17 ticks after command onset; released travel crossed 9–15 ticks after the stop let go. Both exceed the earlier six-tick example under these arbitrary plant parameters. Peak actual constraint reaction was 0.60 for the proximal jam and 0.306 for the distal clamp.

Hub-relative travel error was at most 0.002284; MLS strain error at most 0.002049. Halving the integration substep changed a position by at most 0.001555. The camera transform preserves clean spring lengths to within 1e−12. Verified all 24 mechanical trajectories and four independent noisy sensor replays. [Raw traces](../../volumes/results/dynamic_patch_20261210T215510365081Z.json), SHA-256 `ffd0e425d10c489128330afb247de264335e253eb5c857e35cb907405f138c67`.

Next structural question: test a mechanically measured 'engaged' event separate from confirmation of completed travel, and a rule for stopping when held load persists. Both should remain local to the actuator and use a duration bound tested independently of the beat clock's precision.
