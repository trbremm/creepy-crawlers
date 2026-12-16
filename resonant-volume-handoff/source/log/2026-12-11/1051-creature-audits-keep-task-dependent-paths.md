> Local edition, 15 December 2026. Outside paths are plain citations. Administrative footer omitted where applicable.

## 2026-12-11 10:51 — Creature audits keep task dependent paths

Ran the actual shelf rigs with CPU PyTorch 2.15.0 and MuJoCo 4.1.0, using
the prediction (original reference `1043-prediction-for-entropy-cuts-in-three-creatures.md`).
The flight and biped episodes ran for 4 s and seeing-bug episodes for 12 s.
Seed 1–3 each ran in a selection world and a validation world. The fly
used worlds 500 and 503, the biped 900 and 903, and the bug 100000 and
100003. The measured task trajectories had to agree to 1e-8, score fields
had to agree, and no designated task port could lose more information at
either tested readout resolution.

The fly candidates disconnect the unused y outputs while leaving each
adder state update in place. For the biped, a second run removes the
mark volume from the block of recurrent updates and supplies zero in
its old interface slot. For the bug, the candidate runs just one eye
pass in place of the two reflected passes. Readout metrics follow the
closed-loop comparisons and use reset simulations with the original
controlled inputs, not the live world trajectories.

| Setup | Candidate | Matching trajectories | Joint leakage before → with candidate at width 0.0625 |
|---|---|---:|---:|
| Fly | Disconnect climb y and turn y | 6/6 | 0.055918 → 0 bits |
| Biped fixed speed | Remove mark volume | 6/6 | 0 → 0 bits |
| Biped walk to mark | Remove mark volume | 0/6 | 0.055918 → 0 bits |
| Seeing bug | Remove mirror pass | 0/6 | 1.140518 → 1.584963 bits |

The fly ate 33 fruits in six runs with no crashes, with and without the
cuts. The biped's end error in walk-to-mark mode grew from 0.041–0.206 m
to 0.954–1.112 m when the volume was removed. The bug ate 12 fruits in
the original runs and 13 with the cut. The mirror was kept because the
probe lost steering information, leakage increased, and all trajectories
changed under the declared contract.

### Nonlinearity check

Held each nuisance input fixed and sampled five evenly spaced target
levels. For each task port, require a pointwise match within 1e-8 and
record the peak absolute second difference. The fly cuts had zero raw
output difference and preserved a peak second difference of 0.003734
arrow units. A line through the original response's endpoints had zero
second difference, yet preserved all target bits in all 12
seed × port × resolution checks in each fold. The seeing-bug cut moved
its steering response by as much as 1.371 in the readout's units.
The inactive biped mark has no task readout in fixed-speed mode. The
five-level check covers static curves at tick 32 on this grid.

`python energy/creature_trials.py <fly|biped|bug> output.json` produces
paired trials. Add `--response-only` for the five-level sweeps. The fly
was run in parallel using `--seed` and the three rows lists were joined
in seed order. The raw trial directory (original reference `../../energy/results/creature_prune_20261211/`)
contains both inputs to the pass.
`node energy/creature_prune.js energy/results/creature_prune_20261211`
reproduces the report (original reference `../../docs/energy/results/creature_prune_20261211.json`).
