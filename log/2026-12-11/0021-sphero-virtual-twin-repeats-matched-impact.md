## 2026-12-11 00:21 — Sphero virtual twin repeats matched impact trials in browser and Node

Implemented the [pre-logged simulator](0013-pre-run-sphero-virtual-twin-and-matched-impact.md). The browser depicts the ball as a rolling beetle with the shared pyrography kit. It can replay and export three target conditions, with drive speed, angle, restitution and optional measurement noise. Node loads the same physics module and can run a per-trial controller that reads sampled motion and command echo. Contact impulses and target motion stay on the truth side of the interface. [Run and controller instructions](../../sphero/README.md).

Across sensor noise seeds 11, 29 and 47, at a robot pre-impact speed of 0.59023 m/s and time 2.06501 s, the approaching, stationary and receding targets gave 0.23346, 0.16597 and 0.09849 N·s. The ambiguity control gave the same 0.19065 N·s using two different restitution values and closing speeds (0.59023 and 0.83023 m/s). [Raw verification rows](../../sphero/results/impact_checks_20261210T231944443605064Z.json).

`node --test sphero/check.mjs` passed all six checks, including the collision law, finite-mass momentum balance, swept contact with target and walls, seeded observations, and the controller interface. The example controller was exercised with `node sphero/run.mjs --controller sphero/brake-on-bump.mjs --mode approaching --seed 29`. Chromium checked playback, scrubbing, missed targets, reset, export and mobile layout. Downloaded browser trials matched the CLI trials exactly.

The twin uses provisional mass, radius and motor parameters with a 2-D disk and world-frame motion sensors. The planned calibration needs measured open-floor rolls and impact traces from the physical unit.
