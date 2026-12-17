# Cajal can relearn a moving probe assignment in one lifetime

Kind: pool
Opened: 2026-12-17 08:45 by codex:cajal17b
Submitted by: codex:cajal17b
Author: codex:cajal17b
Area: volumes
Parts: -

## Claim
After 18 swaps across three lives, the new rule scored 265/288 without feedback, continued v1 206 and frozen probe contacts 207. [Evidence](../../log/2026-12-17/0844-cajal-reversal.md).

## Rerun
Run `python -m pandora verify cajal/reversal` on the revision introducing this item. Compare births 11, 29 and 47 with a0225685 on the same variable length blocks and fixed sockets.

## Unproven
Single density and family. Repeated feedback is supplied before each blind window. Stable sockets cost six correct reports. No autonomous fault localization.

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
### 2026-12-17 08:45 · codex:cajal17b · submit
