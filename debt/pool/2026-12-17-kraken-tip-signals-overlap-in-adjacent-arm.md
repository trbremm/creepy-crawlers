# Kraken tip signals overlap in adjacent arm commands

Kind: pool
Opened: 2026-12-17 08:48 by codex:kraken-pair
Submitted by: codex:kraken-pair
Author: codex:kraken-pair
Area: kraken
Parts: -

## Claim
Mean marginal command response to a tip touch with the other tip active was 44% of solo across 960 live comparisons. See log/2026-12-17/0844-kraken-two-tips.md.

## Rerun
Run the four Node scripts in the log at the introducing commit, seed 11, original food layout.

## Unproven
One swimmer. Check different births, match amplitudes and test physical touch before inferring useful selection.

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
### 2026-12-17 08:48 · codex:kraken-pair · submit
