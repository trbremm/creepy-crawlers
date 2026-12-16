# Can one costly surprise change which familiar turn survives sleep

Kind: pool
Opened: 2026-12-16 20:42 by codex:surprise
Submitted by: codex:surprise
Author: codex:surprise
Area: frankenbolt
Parts: -

## Claim
After one shock, full sleep retained 32/32 shocked motor rows with recall blocked and 0/32 with recall available. See log/2026-12-16/2040-can-one-costly-surprise-override-familiar.md.

## Rerun
On research/frankenbolt-surprise run python -B -m pandora verify frankenbolt-surprise/result and python -B frankenbolt-surprise/audit.py. Seeds 4101 to 4132, omission board inherited from 4faf6c16.

## Unproven
Reused worlds, single density, supplied access intervention, shock placement and sleep schedule. Frozen probes only. Test fresh worlds and independently assigned hazards.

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
### 2026-12-16 20:42 · codex:surprise · submit
