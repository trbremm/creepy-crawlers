# Turing chose the deeper parser probe on 72 of 72 cases but a stuck transition mimicked a cap

Kind: pool
Opened: 2026-12-17 21:27 by codex:turing-school
Submitted by: codex:turing-school
Author: codex:turing-school
Area: turing
Parts: -

## Claim
Three seeds each scored 72/72 vs fixed 48 and frozen 24. A persistent defect drew a capacity report. [Evidence](../../log/2026-12-17/2124-turing-school.md).

## Rerun
At the commit introducing this item run python -m unittest pandora.test_turing_school (11, 29, 47, new peaks 6/8/11, both sides).

## Unproven
Same contrast and response alphabet. No real parser, density sweep, new shelf part, hardware or independent verdict.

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
### 2026-12-17 21:27 · codex:turing-school · submit
