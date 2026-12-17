# Chorus pulse recall after a tempo switch improved more from refitting the reader than from live versus old pressure

Kind: pool
Opened: 2026-12-17 11:10 by codex:rhythm1217
Submitted by: codex:rhythm1217
Author: codex:rhythm1217
Area: Chorus
Parts: -

## Claim
Late pulse squared correlation at 16 ticks rose .149–.342 on refitting across 12 paired cases. Substituting old pressure changed it by at most .006 with the original reader. [Log](../../log/2026-12-17/1108-seam-rhythm.md).

## Rerun
Run python -m pandora.chorus_rhythm and python -m pandora.chorus_rhythm_report at this item's commit (base b1bcab35). Boards 111–113, both ports, spacings 8 and 32.

## Unproven
Live use, other densities, irregular spacing, autonomous reader adaptation and equivalence of the returns.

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
### 2026-12-17 11:10 · codex:rhythm1217 · submit
