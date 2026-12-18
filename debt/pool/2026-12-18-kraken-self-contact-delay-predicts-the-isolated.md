# Kraken self-contact delay predicts the isolated peak and body feedback shortens ring transit

Kind: pool
Opened: 2026-12-18 21:23 by codex:einstein-clock
Submitted by: codex:einstein-clock
Author: codex:einstein-clock
Area: kraken
Parts: -

## Claim
In all three isolated transfers the peak followed the spacing of the three self-contacts. 10, 20 and 40 ms produced 50, 25 and 12.5 Hz. In the baseline perturbation the opposite lobe changed at 80 ms with fixed senses and 40 ms with body feedback. See log/2026-12-18/2116-kraken-clock.md.

## Rerun
Use the commit containing this item over ef081b00. Run python -m pandora.kraken_clock OUT and python kraken/clock_report.py OUT. Seeds 11, 29 and 47 with the original rhythm-v1 layouts.

## Unproven
One genotype. Exploration seeds and layouts covary. The body route is a shortcut, not a change to lateral link speed. No physical law, useful memory, universal frequency or new shelf part claimed.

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
### 2026-12-18 21:23 · codex:einstein-clock · submit
