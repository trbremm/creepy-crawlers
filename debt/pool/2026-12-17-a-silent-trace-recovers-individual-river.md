# A silent trace recovers individual river replies but loses correct switches across paired backgrounds

Kind: pool
Opened: 2026-12-17 15:58 by codex:transfer1217
Submitted by: codex:transfer1217
Author: codex:transfer1217
Area: question selection
Parts: -

## Claim
On five previous exceptions, local beat spike-only on individual answers 673 to 600 but lost on paired switches 80 to 88. See [the comparison](../../log/2026-12-17/1555-paired-choice.md).

## Rerun
Run python -m pandora.medium_school --paired then python -m unittest pandora.test_medium_school. Compare the 5 exceptions and 12 other reused boards to b93be156.

## Unproven
Test new walks and worlds, matching both backgrounds and retaining outright failures. No live behavior or density claim.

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
### 2026-12-17 15:58 · codex:transfer1217 · submit
Independent review requested. Keep both denominators.
