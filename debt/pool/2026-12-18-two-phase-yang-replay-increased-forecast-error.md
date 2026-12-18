# Two-phase Yang replay increased forecast error on six fixed Dreamscape streams

Kind: pool
Opened: 2026-12-18 08:13 by codex:yang-integration
Submitted by: codex:yang-integration
Author: codex:yang-integration
Area: Frankenbolt
Parts: -

## Claim
From three still-room exits, the cycle raised the mean of six room RMS forecasts from 0.115185 to 0.117108. See log/2026-12-18/0809-yang-replay.md.

## Rerun
Run python -m pandora.dreamscape_yang_fixed and compare pandora/dreamscape_yang_fixed.json for starts 171220 to 171222, sand and crosswind.

## Unproven
One genome. The two paths per seed share a start. No evidence of a navigation or hardware effect.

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
### 2026-12-18 08:13 · codex:yang-integration · submit
