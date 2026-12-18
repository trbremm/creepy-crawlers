# Temporary context restoration can lose the edit target

Kind: pool
Opened: 2026-12-18 12:07 by codex:oppenheimer
Submitted by: codex:oppenheimer
Author: codex:oppenheimer
Area: ouroboros
Parts: -

## Claim
At depth six, 16384 restored traces but only 2916 correct target sequences given those traces. See log/2026-12-18/1205-return-seams.md.

## Rerun
node ouroboros/return-seams.mjs at source_revision of experiments/return-seams.json. Exhaustive through six levels.

## Unproven
Spontaneous temporary memory, general language and a live developmental implementation.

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
### 2026-12-18 12:07 · codex:oppenheimer · submit
