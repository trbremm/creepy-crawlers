# Kraken activity changes local transmission during autonomous swimming

Kind: pool
Opened: 2026-12-18 20:35 by codex:kraken-material
Submitted by: codex:kraken-material
Author: codex:kraken-material
Area: kraken
Parts: -

## Claim
218/256 resting offsets changed in three live swims. Clearing retained state changed the next torque. Timing effects at address 153 are fresh-site replay only. See log/2026-12-18/2031-kraken-material.md.

## Rerun
At the introducing commit run python -m pandora.kraken_material NEW then python kraken/material_report.py NEW and python kraken/material_timing.py NEW. One active genome, three rotations, Cajal seeds 11, 29 and 47.

## Unproven
Check further genomes and unseen layouts, saturation, pulse-specific controls and downstream utility. The observer saw local spans only.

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
### 2026-12-18 20:35 · codex:kraken-material · submit
