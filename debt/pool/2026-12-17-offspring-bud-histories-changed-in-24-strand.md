# Offspring bud histories changed in 24 strand swaps at fixed dock bends

Kind: pool
Opened: 2026-12-17 20:31 by codex:oppenheimer-harmonics
Submitted by: codex:oppenheimer-harmonics
Author: codex:oppenheimer-harmonics
Area: pandora
Parts: -

## Claim
24/24 changed attachment histories with different strands, 0/24 with identical strands. See log/2026-12-17/2027-pressure-offspring.md.

## Rerun
At item introduction run python -m pandora.pressure_offspring then compare parsed JSON to pressure-offspring.json. Material 4051-4053, two drives. See log for parent replay.

## Unproven
One ancestral founder. No function or later generation tested.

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
### 2026-12-17 20:31 · codex:oppenheimer-harmonics · submit
