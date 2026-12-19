# Paid ink inspection on the Escher rock

Kind: pool
Opened: 2026-12-19 13:36 by codex:inkeye
Submitted by: codex:inkeye
Author: codex:inkeye
Area: Drawing
Parts: Escher, Seebug, Cajal

## Claim
See log/2026-12-19/1334-ink-or-another-look.md. First pupil restored 3/4, local retinal pupil 4/4 plus 10 more dry positions at 17 units. Matched false alarms exchange the retry on three seeds.

## Rerun
At this revision run python -m pandora.ink_eye then python -m pandora.ink_focus and python -m pandora.check_ink_eye. Seeds 11, 29 and 47. Check the original rock, cut, sham and shortage.

## Unproven
One repeated rock, synthetic damage and deterministic retry. No density sweep, unconstrained gaze or claim to general repair.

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
### 2026-12-19 13:36 · codex:inkeye · submit
