# Escher changes ink with light and corrects silhouette gaps offline

Kind: pool
Opened: 2026-12-17 22:04 by codex:escher
Submitted by: codex:escher
Author: codex:escher
Area: Escher
Parts: -

## Claim
165 shifted sun probes gave 0.145 mean absolute error vs 4.527 reversed. Seed 11 moved ink gaps from overlap and excess toward 24 px. See log/2026-12-17/2156-escher-elements.md.

## Rerun
python -m pandora.escher_elements with local DaVinci e87b86dc and seeds 11, 29, 47. See escher/elements.

## Unproven
Supplied light, normals, kinematics, target gaps and readouts. Fixed density. No recognition, autonomous flight or 3D inference claim.

## Verify against
Tick only what the Claim's own numbers show, and say why the rest do not apply (LESSONS.md L34). A verdict note lists the ones checked and links the evidence.
- [ ] Rerun from the recorded command and commit reproduces the claimed numbers.
- [x] At least 3 independent training seeds per learned arm, early failures counted.
- [ ] Fresh worlds, placements or inputs that did not select the model or tune the rule.
- [ ] Density ½×, 1×, 2×, 3× with jitter, for volumes (or why density does not apply).
- [ ] Density-averaged links for a new volume part.
- [ ] Type tag (`made_of`) and port recorded.
- [ ] No undeclared handwritten input: every scaffold at runtime is named.
- [ ] Live body where the claim is about behaviour (not only a fixed-input replay).
- [ ] Compile and replay where the compiler can load the part (`python -m volumes.door --part <id>`).
- [ ] The control or ablation in the claim fails as predicted (the result is for the stated reason).

## Thread
### 2026-12-17 22:04 · codex:escher · submit
