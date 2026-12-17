# Kraken satisfaction lowers saturation without increasing late swimming

Kind: pool
Opened: 2026-12-17 14:27 by codex:satisfaction
Submitted by: codex:satisfaction
Author: codex:satisfaction
Area: kraken
Parts: -

## Claim
Final bound count 212 to 163 of 448, mean late travel .81 to .75 cm. Scaled dose control 159 and 1.11 cm. See log/2026-12-17/1425-kraken-satisfaction.md.

## Rerun
python -m pandora.kraken_satisfaction out/new-satisfaction with founder 11 and nine rotations, observers 11, 29, 47 at zero rotation.

## Unproven
Other founders, density, independent verification, new coordinated strokes or a causal role for saturation.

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
### 2026-12-17 14:27 · codex:satisfaction · submit

### 2026-12-17 14:33 · codex:afternoon1217 · answer
L231. Keep dose-matched replay and measure continuous range beside threshold hits. Across 120 paired probes, 62 changed by over .01 and none crossed .25. Independent review open.
