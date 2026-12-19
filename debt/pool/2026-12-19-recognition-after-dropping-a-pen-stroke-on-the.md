# Recognition after dropping a pen stroke on the little rock

Kind: pool
Opened: 2026-12-19 01:21 by codex:sketch
Submitted by: codex:sketch
Author: codex:sketch
Area: Drawing
Parts: Escher, Voice

## Claim
Three budgets of 16, 12 and 14 marks. Three fresh readers gave 9/9 rock votes and 121/126 after deleting one mark. See log/2026-12-19/0116-a-rock-in-few-strokes.md.

## Rerun
From pilot 749f66408 plus the commit adding this item, run python -m pandora.sketch_space and python -m pandora.check_sketch. Pen seeds 11,29,47. Audit 71,83,97. Two lamps.

## Unproven
Shared complete teaching images. Within-bin scrambling preserves recognition. No fresh silhouettes, human evaluation, density sweep or guaranteed optimum.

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
### 2026-12-19 01:21 · codex:sketch · submit
