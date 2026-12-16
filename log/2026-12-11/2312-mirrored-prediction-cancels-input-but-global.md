## 2026-12-11 23:12 — Mirrored prediction cancels input but global supercriticality latches

[Pre-run prediction](2311-prediction-for-mirrored-sensory-prediction-and.md). `python cog/critical_prediction_probe.py` ran a mathematical ring with identical nearest-neighbour local updates at 16, 64 and 256 sites, three fixed gains and three input-phase seeds. No part was trained, no animal supplied sensory activity, and the predicted signal was copied exactly from the input except for prescribed discrepancies. This is an analytical geometry reference, not a component deployed in the nervous system.

At 64 sites with a uniform +0.0001 initial perturbation:

| Linearized spectral radius | Matched input, RMS at tick 159 | Persistent discrepancy, RMS at tick 99 | RMS 60 ticks after discrepancy removed |
|---|---:|---:|---:|
| .85 | effectively 0 | .190 | .000008 |
| 1.00 | .0001 | .298 | .092 |
| 1.15 | .592 | .627 | .592 |

The radius is the zero-state Jacobian's radius, not inferred from activity size. In this normalized ring it equals the gain. At 1.15 a tiny perturbation grows into a saturated state even when predicted and sensed inputs match; the same occurs with negative perturbation in the opposite direction. At exactly zero initial activity the matched condition stays exactly zero, but that equilibrium is unstable above 1. The 1.15 response therefore does not selectively report surprise. At .85 it settles after a discrepancy; at 1.0 it retains residual activity much longer, but no claim of biological criticality follows from this finite deterministic toy.

One sign-flip reverses the scalar test signal and two restore it; this checks the sign operation algebraically, not a trained mirror-pair volume or a spatial symmetry under body reflection. Exact cancellation in the matched trial assumes perfect simultaneous prediction. A blocked motion and a useful unexpected motion with identical sensed-minus-predicted histories give the same response, because the input does not encode want, action or consequences. [Raw traces](../../cog/results/critical_prediction_probe_20261211.json).

Decision: do not equate any high response with supercriticality, and do not keep the whole network globally supercritical as a solution. Next investigate whether a distributed learned predictor and locally regulated recurrent dynamics can amplify sustained prediction mismatch while staying quiet under matched input and recovering after the cue disappears; test noise, delay, good versus bad surprise, body direction and mirror controls. Its operation must arise from trained/geometry-based parts, not a handwritten mismatch threshold or switch.

