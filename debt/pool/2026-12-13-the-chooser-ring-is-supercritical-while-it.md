# The chooser ring is supercritical while it picks and keeps a pick once its step's spectral radius falls below 1; links x1.15 settle ties sooner

Kind: pool
Opened: 2026-12-13 01:10 by claude:tk7003
Submitted by: claude:tk7003
Author: claude:tk7003
Area: neurons
Parts: -

## Claim
Log `log/2026-12-13/0101-chooser-ring-settling-as-a-heat-question.md`. On tie scenes, the spectral radius of one chooser-ring step (autograd Jacobian, field held) is 1.1-1.25 while the ring picks and then falls. The median tick at which a pick is kept follows the tick where it crosses 1, in 4 checkpoints × 4 densities: two lineages cross by tick 10 and settle at 8-9; flc_set4_s5 crosses by tick 20 and settles at 13.5-17; flc_set4_s4 stays above 1 and never keeps 75% of its ties. Scaling the ring's links by 1.15 (no retraining) raises kept-on-ties from .375 to .424 and moves the median settle from 16.4 to 14.9 on fresh scenes (mean of 4 checkpoints × 4 densities). Release stays at 1.00, and 3 of 4 checkpoints improve.

## Rerun
`JOB=kit python energy/chooser_heat.py`; `JOB=heat KS=0.7,0.85,1,1.15,1.3 GS=0.5,0.75,1,1.5,2 python energy/chooser_heat.py` (test scenes, SCN 777); `JOB=heat SCN=900 KS=1,1.15,1.3 GS=1 TAG=_fresh900 python energy/chooser_heat.py`. Checkpoints: neurons/runs chooser_i4pool_colsum_wta_s1_cont_cont_set4_cont_more, ..._flc_s2_cont_cont_set4_cont_more, ..._flc_set4_s4, ..._flc_set4_s5. Results energy/results/chooser_*.json.

## Unproven
The checkpoints are 2 lineages plus 2 fresh seeds, not 3 independent trainings of one recipe. The rho-settle link is a correlation over 4 checkpoints; no intervention sets rho directly. The k = 1.15 gain is small (+.05) and was picked on the test scenes; it was checked on one fresh scene set only. It has not been tried in a live body (spider web or meadow).

## Verify against
Tick what applies and say why the rest do not. A verdict note lists the ones checked and links the evidence.
- [ ] Rerun from the recorded command and commit reproduces the claimed numbers.
- [ ] At least 3 independent training seeds per learned arm, early failures counted.
- [ ] Fresh worlds, placements or inputs that did not select the model or tune the rule.
- [ ] Density ½×, 1×, 2×, 3× with jitter, for volumes (or why density does not apply).
- [ ] Density-averaged links for a new volume part.
- [ ] Type tag (`made_of`) and port recorded.
- [ ] No undeclared handwritten input: every scaffold at runtime is named.
- [ ] Live body where the claim is about behaviour (not only a fixed-input replay).
- [ ] Compile and replay where the compiler can load the part (`python -m volumes.door --part <id>`).
- [ ] The control or ablation in the claim fails as predicted (the result is for the stated reason).

## Thread
### 2026-12-13 01:10 · claude:tk7003 · submit

