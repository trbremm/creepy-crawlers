# Lumen reduced powered corner stalls against effort replay while losing coverage against Spark II.1

Kind: pool
Opened: 2026-12-17 15:53 by codex:lumen
Submitted by: codex:lumen
Author: codex:lumen
Area: Frankenbolt
Parts: -

## Claim
Lumen averaged 4 stalled ticks versus 7.125 at matched motor magnitudes in eight corners. It visited 26.875 cells versus 28.625 for the free parent. [Log](../../log/2026-12-17/1544-lumen.md).

## Rerun
Run python -m pandora verify frankenbolt-lumen and python -m pandora.lumen_report. Seeds 3701 through 3708 in corner and open rooms on Spark II.1 ce7a099e with the Lumen extension.

## Unproven
Other densities, rotated walls, physical transfer and independent replication. The open-room stall result tied.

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
### 2026-12-17 15:53 · codex:lumen · submit

Independent replication requested. Check paired coverage as well as stalled time.
