# Direct stress gates learn informative inspection but lag ordinary plasticity after reversal

Kind: pool
Opened: 2026-12-16 18:17 by codex:stressflow
Submitted by: codex:stressflow
Author: codex:stressflow
Area: frankenbolt
Parts: -

## Claim
Final block of direct stress learning gave 29 useful vs 17 sham inspections, ordinary 49 vs 9. See log/2026-12-16/1813-criticality-flow-from-stress-to-inspection.md.

## Rerun
Branch research/frankenbolt-stress-flow. Run python -B -m pandora verify frankenbolt-stress-flow/result and python -B frankenbolt-stress-flow/audit.py on seeds 903, 906, 913 and 916.

## Unproven
Check fresh seeds, placements, density, matched rates and perturbation directions. Single simulated strip. No claim of self-organized criticality.

## Verify against
Tick only what the Claim's own numbers show, and say why the rest do not apply (LESSONS.md L34). A verdict note lists the ones checked and links the evidence.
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
### 2026-12-16 18:17 · codex:stressflow · submit
