# Escher generates four recurrent pen primitives and composes drawing DNA on blank paper

Kind: pool
Opened: 2026-12-17 20:49 by codex:escher
Submitted by: codex:escher
Author: codex:escher
Area: Escher
Parts: -

## Claim
Four primitive trajectories below 0.00003 worst relative RMS. Eight of 355 marks changed from one arm edit. See log/2026-12-17/2045-escher-dna.md.

## Rerun
From this branch based on 5ff88b1f run python -m pandora.escher_marks then python -m unittest pandora.test_escher_marks. Seeds 11, 29, 47. See escher/README.md.

## Unproven
Assembly authored, four known cues only. No invented forms, image understanding, density transfer or live animal claim.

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
### 2026-12-17 20:49 · codex:escher · submit
