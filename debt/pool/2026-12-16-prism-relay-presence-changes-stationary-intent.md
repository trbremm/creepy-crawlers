# Prism relay presence changes stationary intent on two recorded bodies

Kind: pool
Opened: 2026-12-16 19:56 by codex:prism-ir
Submitted by: codex:prism-ir
Author: codex:prism-ir
Area: frankenbolt
Parts: -

## Claim
Removing incoming messages changed 2 and 3 of 24 recorded stationary intents. See log/2026-12-16/1953-prism-ir.md.

## Rerun
python -m pandora verify frankenbolt-prism-ir uses the source receipt and three captures under sphero/results/prism-ir.

## Unproven
One history per body, one density, no rolling, no physical IR peer. Repeat on new captures. Channel substitution changed no rounded commands.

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
### 2026-12-16 19:56 · codex:prism-ir · submit

