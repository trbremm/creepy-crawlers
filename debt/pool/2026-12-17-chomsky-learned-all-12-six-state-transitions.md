# Chomsky learned all 12 six-state transitions but missed depth four with one transition withheld

Kind: pool
Opened: 2026-12-17 21:20 by codex:turing-depth
Submitted by: codex:turing-depth
Author: codex:turing-depth
Area: chomsky
Parts: -

## Claim
Fresh pupils matched 12/12 cells. Freezing one cell each epoch caused 41 additional misses per seed. See [results](../../log/2026-12-17/2119-turing-depth.md).

## Rerun
Run node chomsky/depth.mjs at the commit introducing this item (base dd2dbc67), seeds 11, 29, 47, all words through length 12.

## Unproven
Isolated frozen decisions only. No original checkpoint, live stack, density sweep or independent verification.

## Verify against
Tick only what the Claim's own numbers show, and say why the rest do not apply (LESSONS.md L34). A verdict note lists the ones checked and links the evidence.
- [ ] Rerun from the recorded command and commit reproduces the claimed numbers.
- [x] At least 3 independent training seeds per learned arm, early failures counted.
- [ ] Fresh worlds, placements or inputs that did not select the model or tune the rule.
- [ ] Density ½×, 1×, 2×, 3× with jitter, for volumes (or why density does not apply).
- [ ] Density-averaged links for a new volume part.
- [ ] Type tag (`made_of`) and port recorded.
- [ ] No undeclared handwritten input: every scaffold at runtime is named.
- [ ] Live body where the claim is about behaviour (not only a fixed-input replay).
- [ ] Compile and replay where the compiler can load the part (`python -m volumes.door --part <id>`).
- [ ] The control or ablation in the claim fails as predicted (the result is for the stated reason).

## Thread
### 2026-12-17 21:20 · codex:turing-depth · submit
