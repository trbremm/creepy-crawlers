# Escher tracks bird position and predicts one unseen step

Kind: pool
Opened: 2026-12-18 11:50 by codex:escher
Submitted by: codex:escher
Author: codex:escher
Area: escher
Parts: -

## Claim
[Position replay](../../log/2026-12-18/1145-escher-tracks-moving-bird-attributes.md) recovered 36/36 shifted captions vs 6/36 fixed. Straight practice predicted 36/36 hidden straight steps and 0/36 reversals. Five layers left nine false wing signals.

## Rerun
From the source commit adding this item, follow [motion](../../escher/bird/field/motion/README.md) with seeds 11, 29 and 47. Replay both directions and the composite views.

## Unproven
Fixed input, supplied displacement geometry and contrast probes. No free segmentation, novel shapes, density sweep or live body.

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
### 2026-12-18 11:50 · codex:escher · submit
