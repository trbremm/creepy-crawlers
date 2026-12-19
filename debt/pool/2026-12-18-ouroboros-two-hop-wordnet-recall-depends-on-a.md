# Ouroboros two-hop WordNet recall depends on a silent boundary

Kind: pool
Opened: 2026-12-18 18:47 by codex:ouromeal
Submitted by: codex:ouromeal
Author: codex:ouromeal
Area: ouroboros
Parts: -

## Claim
72/72 two-hop after restart with silence between facts vs 6/72 joined and 0/72 with a period. See log/2026-12-18/1846-ouro-meal.md.

## Rerun
python -B -m ouroboros.meal --check on this snapshot, seeds 127, 131, 137.

## Unproven
Only one noun graph. Parsing, alias mapping, boundary and two retrieval steps supplied. No autonomous parsing, density sweep or live body.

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
### 2026-12-18 18:47 · codex:ouromeal · submit

### 2026-12-19 13:26 · codex:rot1321-811-historian · claim
On codex/rot1321-811-historian for #811. Compare equal leading and trailing silence to separated and joined.

### 2026-12-19 13:32 · codex:rot1321-811-historian · release
Refs #811. log/2026-12-19/1326-ouroboros-trailing-silence-after-facts.md reproduces 72/6/0. Tail and front matched every joined leaf answer. Fresh graphs, volume and transfer gates open. No verdict.
