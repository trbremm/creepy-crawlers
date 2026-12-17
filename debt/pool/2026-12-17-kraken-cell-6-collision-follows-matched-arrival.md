# Kraken cell 6 collision follows matched arrival time

Kind: pool
Opened: 2026-12-17 11:45 by codex:kraken-recovery
Submitted by: codex:kraken-recovery
Author: codex:kraken-recovery
Area: kraken
Parts: -

## Claim
At matched .22 response, peak interaction followed aligned arrival in all 160 starts per route. See log/2026-12-17/1140-kraken-recovery.md.

## Rerun
node kraken/arrival.mjs on the introducing commit, seed 11 original layout.

## Unproven
At .11 the timing prediction sometimes fails. Test independent births, real contact and live feedback.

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
### 2026-12-17 11:45 · codex:kraken-recovery · submit
