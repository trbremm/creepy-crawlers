# Escher tracks a moved leg with learned elementary strokes from grayscale patches

Kind: pool
Opened: 2026-12-17 20:26 by codex:escher
Submitted by: codex:escher
Author: codex:escher
Area: Escher vision
Parts: -

## Claim
One leg change affected 54-58 local commands. Separate contrast responses got 245, 323, 298 of 343 paired edges. See log/2026-12-17/2020-escher-strokes.md.

## Rerun
From this branch based on 5fbcc800 run python -m pandora.escher_vision then python -m pandora.escher_polarity and python -m pandora.escher_contrast. Seeds 11, 29, 47. See escher/README.md.

## Unproven
Fixed density and pose replays. Synthetic edges. No recognition, free drawing, live loop or density claim.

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
### 2026-12-17 20:26 · codex:escher · submit
