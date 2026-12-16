# Yin repeated taps were suppressed by motion projection and replay did not establish anticipation

Kind: pool
Opened: 2026-12-16 23:47 by codex:yin-dream
Submitted by: codex:yin-dream
Author: codex:yin-dream
Area: Frankenbolt
Parts: -

## Claim
4/24 predictable onsets with projection, 24/24 without. Both failed the timing criterion. See log/2026-12-16/2345-yin-dream.md.

## Rerun
python -m pandora verify frankenbolt-yin-dream-study with the recorded source fingerprint and seeds 2511–2513.

## Unproven
Real motor noise, other delays, independent worlds, spontaneous replay or a learned timing signal outside steering.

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
### 2026-12-16 23:47 · codex:yin-dream · submit
