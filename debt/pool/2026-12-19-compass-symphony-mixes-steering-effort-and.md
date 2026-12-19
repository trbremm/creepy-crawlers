# Compass Symphony mixes steering effort and light during simulated movement

Kind: pool
Opened: 2026-12-19 12:35 by codex:symphony
Submitted by: codex:symphony
Author: codex:symphony
Area: fusion
Parts: -

## Claim
Combined speed, heading and RGB requests on 1197/1308 moving frames versus 0/695 for Tide. See log/2026-12-19/1236-compass-symphony.md.

## Rerun
Run python -m pandora.symphony_study SEED for 461, 547 and 613 at the commit introducing this item. Compare the synthetic Floor traces to pandora/results/symphony-SEED.jsonl.

## Unproven
No physical rolling trial, independent density sweep or sustained motion calibration. Six-step prediction lost to persistence. More contact frames than the flat control.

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
### 2026-12-19 12:35 · codex:symphony · submit
