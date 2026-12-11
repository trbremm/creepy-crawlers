## 2026-12-10 23:25 — Tentacle wrap completion needs a regrasp event

[Fixed protocol](2323-pre-run-buffered-completion-in-the-tentacle.md). Cloud command: `MUJOCO_GL=disable REACH=pose BEND=wrap T_DROP=5 T_END=7 TP=1 /workspace/work/motor-venv/bin/python walk/tentacle_wrap_buffer_probe.py`. MuJoCo 4.1.0, 108 matched worlds, 324 arm-worlds. Stock reach, handover, gravity compensation and local curl geometry reused. The two buffered arms have identical contact evidence criteria and differ only in held completion. The arm is holding a target joint angle during completion, with muscle compensation active. This is a sustained grasp scaffold, not the live feeding game.

| Segments | World seed | Stock single touch | Rolling buffered | Held buffered |
|---|---:|---:|---:|---:|
| 12 | 1410100 | 10/18 | 10/18 | 10/18 |
| 12 | 1410200 | 9/18 | 11/18 | 9/18 |
| 12 | 1410300 | 8/18 | 8/18 | 8/18 |
| 16 | 1410100 | 11/18 | 12/18 | 12/18 |
| 16 | 1410200 | 14/18 | 14/18 | 14/18 |
| 16 | 1410300 | 12/18 | 12/18 | 12/18 |
| Total | | 64/108 | 67/108 | 65/108 |

All arms handed over in 106/108 cases. Zero objects were launched. Rolling restarted curl 30 times across 17 worlds. Held had zero restarts. On matched outcomes held gained one hold and lost none versus stock; it lost two and gained none versus rolling. It missed the pre-logged bar of at most one lost hold, so the evidence does not justify replacing the existing controller. The difference is small and concentrated in one 12-segment seed. A completed bend and a sustained grasp have different lifetimes; a separate regrasp request on confirmed contact loss would let a held stroke stay complete while the task recruits a new stroke.

[Raw output](../../walk/results/tentacle_wrap_buffer_20261210T222459016028Z.json), SHA-256 `14f254620e7c19793b1d6b2a4d0023705558e6602e89d5bd31f587e2e838958b`. Checked three exact recording replays, one per arm, and matched the stock arm against the original factory path. Added a narrow optional factory argument to keep current tentacle callers on the same stock implementation.
