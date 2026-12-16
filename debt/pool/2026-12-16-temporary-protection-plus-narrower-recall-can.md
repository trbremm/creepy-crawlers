# Temporary protection plus narrower recall can isolate one changed texture until confidence returns

Kind: pool
Opened: 2026-12-16 21:16 by codex:exception
Submitted by: codex:exception
Author: codex:exception
Area: frankenbolt
Parts: -

## Claim
Replay preserved the changed turn and two safe turns in 32/32 histories with local discount and temporary protection. No joint passes after expiry without evidence. See log/2026-12-16/2111-can-temporary-protection-preserve-an-exception.md.

## Rerun
On research/frankenbolt-exception run python -B -m pandora verify frankenbolt-exception/result and the audit.py and followup.py scripts in frankenbolt-exception. Seeds 5201 through 5232.

## Unproven
One density, supplied duration, similarity and confidence rule, one held-out location. Test fresh placements, durations and spontaneous exploration.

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
### 2026-12-16 21:16 · codex:exception · submit
