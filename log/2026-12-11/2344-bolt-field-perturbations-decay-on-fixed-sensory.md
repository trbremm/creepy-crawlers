## 2026-12-11 23:44 — BOLT field perturbations decay on fixed sensory streams

[Pre-run prediction](2342-prediction-for-bolt-effort-field-perturbation.md). `python volumes/bolt_effort_twin.py --out volumes/results/bolt_effort_twin_20261211.json` replayed the same 30 archived BOLT streams for three frozen effort checkpoints, three placements and four densities. At tick 40 it perturbed only non-field neuron state by one deterministic random unit direction × 1e-4; the twin received the same later sensory fields. A duplicate packet left both recurrent states untouched. This is a fixed-input local twin, not live feedback through the BOLT body.

| Density | Completed ten-fresh-update horizons | Contracted | Ten-update L2 ratio, minimum–maximum |
|---|---:|---:|---:|
| 0.5x | 270/270 | 270/270 | .148–.548 |
| 1x | 270/270 | 270/270 | .094–.549 |
| 2x | 270/270 | 270/270 | .144–.334 |
| 3x | 270/270 | 270/270 | .103–.317 |

Each count repeats 30 archived cases across nine seed/placement combinations; the original clean sensor traces repeated across labeled seeds. None of the sampled one-fresh-update ratios exceeded 1. The 48 half-density records whose separately measured **final-state** instantaneous Jacobian radius exceeded one also contracted in the ten-update experiment, but the Jacobian was measured at the end of each run, not at the tick-40 perturbation. This does not compare the same local operator or prove how that eigenvector behaves. One random direction can miss growth, and finite ten-update contraction does not prove asymptotic stability or absence of critical dynamics. The archived signals also cannot distinguish wanted from unwanted surprise.

`python volumes/check_bolt_effort_replay.py` passes duplicate-state and stale-horizon checks; no duplicate is counted as a new update. [Raw twin rows](../../volumes/results/bolt_effort_twin_20261211.json). Next derive several perturbation directions from each actual Jacobian at the *same* recorded state, measure their finite-time propagation, and connect a learned prediction/mirror circuit to fresh live-body outcomes before claiming selective supercriticality or struggle awareness.

