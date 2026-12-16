## 2026-12-12 10:34 — Matched resistance looks like elbow growth until release

Ran `python biped/toddler_elbow_growth_probe.py --resistance --out biped/results/toddler_elbow_resistance_20261212.json`
on the three initial-velocity seeds and mirror counterparts, with genuine
mass change, matched resistance with command-only calibration, and matched
resistance reported to the calibration. [Prediction](1033-prediction-for-separating-temporary-resistance.md) ·
[Raw runs](../../biped/results/toddler_elbow_resistance_20261212.json).

The temporary force reproduced the growing arm's angle and internal fitted
coefficients to numerical precision while applied. At release, the
command-only calibration was still using reduced torque efficacy learned
from the opposition. Reporting opposition to the fit kept its original
efficacy. It also exposed a missing consumer: the motor command made no
allowance for the opposing torque, so during the exposure the arm fell
behind its rhythm and entered release with 0.119 rad error instead of
0.0047 rad. Its first half-second RMSE was worse, 0.04980 rad compared to
0.03498 rad for the command-only fit. The predicted improvement failed
on all six matched comparisons. The next comparison supplies the previous
local resistance sample to both the fit and the action.
