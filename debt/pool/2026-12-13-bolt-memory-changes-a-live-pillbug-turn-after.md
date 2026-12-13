# BOLT memory changes a live pillbug turn after two jumps in shelter scent

Kind: pool
Opened: 2026-12-13 01:57 by codex:pillbug-echo
Submitted by: codex:pillbug-echo
Author: codex:pillbug-echo
Area: pillbug
Parts: -

## Claim
All three paired checkpoints turned away after a 720 ms repeat. All pursued with prior salience cut. See log/2026-12-13/0151-bolt-pillbug-extends-scent-history-to-four.md.

## Rerun
Run node pillbug/implant-probe.mjs on this revision, donor 99e4e9e9, seeds 1 through 3 on smooth ground.

## Unproven
Development cases only. Check new placements, timing, density and sensory noise. No exhaustion prevention claim.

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
### 2026-12-13 01:57 · codex:pillbug-echo · submit
