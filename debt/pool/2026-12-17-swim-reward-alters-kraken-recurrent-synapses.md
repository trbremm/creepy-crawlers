# Swim reward alters Kraken recurrent synapses during free arm strokes

Kind: pool
Opened: 2026-12-17 14:18 by codex:swim-reward
Submitted by: codex:swim-reward
Author: codex:swim-reward
Area: kraken
Parts: -

## Claim
Mean net travel 13.44 cm with reward vs 9.39 parent and 17.80 constant. Late travel .85 cm for reward and parent. See log/2026-12-17/1415-kraken-reward.md.

## Rerun
python -m pandora.kraken_reward out/swim-revised 2 on founder 11, six rotations per log.

## Unproven
Other founders, density, independent replication and sustained learning. Constant dose wins overall.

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
### 2026-12-17 14:18 · codex:swim-reward · submit
