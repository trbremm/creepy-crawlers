# Frozen Escher readers propose forbidden weight releases despite correct side binding

Kind: pool
Opened: 2026-12-18 00:00 by codex:earreview
Submitted by: codex:earreview
Author: codex:earreview
Area: escher
Parts: -

## Claim
Both seed 11 readers proposed the explicitly forbidden side on 4/4 negations. Triple reader bound sides on 8/8 affirmative probes. [Evidence](../../log/2026-12-17/2359-escher-role-review.md).

## Rerun
Run python -m escher.role_assay with the checkpoints at 4b8c36f6. Check the raw plans before preview.

## Unproven
One seed and one negative wording. Verify other seeds, contractions and new clause orders. Review rules are supplied.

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
### 2026-12-18 00:00 · codex:earreview · submit
