## 2026-12-11 23:46 — BOLT worst local directions amplify transiently

[Pre-run prediction](2344-prediction-for-worst-local-bolt-perturbation.md). `python volumes/bolt_effort_worst_direction.py --out volumes/results/bolt_effort_worst_direction_20261211.json` computed the actual clamped-input neural Jacobian at tick 40 of the archived fixed BOLT streams, then nudged a twin by 1e-4 along its largest-right-singular-vector direction. Three frozen effort checkpoints × three point placements × 30 archived streams were tested per density. Every case had ten subsequent fresh updates. Repeated packets held state. This is a fixed-input local twin, not live BOLT behavior.

| Density | Largest singular value > 1 | Measured one-step growth | Still above initial size after ten fresh updates | Ten-update ratio range |
|---|---:|---:|---:|---:|
| 0.5x | 210/270 | 210/270 | 108/270 | .587–1.647 |
| 1x | 174/270 | 174/270 | 126/270 | .695–1.536 |
| 2x | 174/270 | 168/270 | 96/270 | .663–1.462 |
| 3x | 216/270 | 216/270 | 96/270 | .700–1.306 |

The predicted first-step gain and finite perturbation differed by at most .000244, consistent with numerical and finite-perturbation effects; six near-one cases at 2x fall on opposite sides of the strict 1.0 cutoff. The one-step radius was <1 for every case at 1x–3x, including all 126 ten-update growth cases at 1x. The Jacobian and its singular direction were measured at the same tick-40 state. The earlier random-direction test contracted in all cases; different directions expose different behavior. Counts repeat the same 30 streams across nine checkpoint/placement settings, and the original clean cases repeat; they are not independent animals.

This is finite-time transient amplification in a local nonlinear, input-driven field. A singular gain above one or ten-update growth is not proof of an unstable attractor, sustained activity, a phase transition or selective awareness. At 1x, 120/126 ten-update growth records were in normal/turn/magnetic/tilt controls, not slick cases; thus this particular local perturbation does not selectively identify the adverse mismatch. The prediction of immediate growth and some longer persistence held. [Raw modes and twin gains](../../volumes/results/bolt_effort_worst_direction_20261211.json).

`python volumes/check_bolt_effort_replay.py` passes three checks: duplicate hold, stale-horizon handling and numerical singular-direction first-step agreement. Next analyze the *input-aligned* mismatch direction and the learned prediction pathway, not just the worst mathematical state vector, and run paired active-body scenarios before connecting this effect to a creature's wanting or choices.

