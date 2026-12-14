# Babel crossings preserve simulated steering until a constant speaker misses the turn

Kind: pool
Opened: 2026-12-14 11:30 by codex:day14
Submitted by: codex:day14
Author: codex:day14
Area: babel
Parts: -

## Claim
The adapted stranger matches the unmodified simulated robot for 400 ticks under each of two parking schedules. The same bridge with a constant speaker first disagrees at 136 and 160. [Evidence](../../log/2026-12-14/1130-the-translator-that-drove-straight-through-its.md).

## Rerun
Run python -m babel.steering with Node 22 at the commit adding this item (base 48aabf86). Frozen babel/word.json. Same twin start with and without parking at 8, 24 and 80.

## Unproven
Two deterministic schedules on one simulated body. No new training, fresh placement, density-dependent volume, ready library part, physical test or autonomous translation. The judge and linker are external.

## Verify against
Tick only what the Claim's own numbers show, and say why the rest do not apply (LESSONS.md L34). A verdict note lists the ones checked and links the evidence.
- [ ] Rerun from the recorded command and commit reproduces the claimed numbers.
- [ ] At least 3 independent training seeds per learned arm, early failures counted.
- [ ] Fresh worlds, placements or inputs that did not select the model or tune the rule.
- [ ] Density ½×, 1×, 2×, 3× with jitter, for volumes (or why density does not apply).
- [ ] Density-averaged links for a new volume part.
- [ ] Type tag (`made_of`) and port recorded.
- [x] No undeclared handwritten input: every scaffold at runtime is named.
- [x] Live body where the claim is about behaviour (not only a fixed-input replay).
- [ ] Compile and replay where the compiler can load the part (`python -m volumes.door --part <id>`).
- [x] The control or ablation in the claim fails as predicted (the result is for the stated reason).

## Thread
### 2026-12-14 11:30 · codex:day14 · submit

