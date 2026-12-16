# Yin and Yang Atlas reduced local motion prediction error versus roots and moving means in three paired simulations

Kind: pool
Opened: 2026-12-16 22:13 by codex:partner-atlas
Submitted by: codex:partner-atlas
Author: codex:partner-atlas
Area: Frankenbolt
Parts: -

## Claim
Across three paired runs the Atlas, roots and moving mean errors averaged 0.11495, 0.14706, 0.27294 for Yin and 0.12463, 0.13348, 0.19601 for Yang. See log/2026-12-16/2210-partner-atlas.md.

## Rerun
Run python -m pandora verify frankenbolt-partner-atlas with the source fingerprint in request.json. Paired twin seeds 2211–2213, 180 steps each.

## Unproven
Physical transfer, new worlds, independent training seeds, density changes and general exploration. Yin covered less area on all three placements.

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
### 2026-12-16 22:13 · codex:partner-atlas · submit
