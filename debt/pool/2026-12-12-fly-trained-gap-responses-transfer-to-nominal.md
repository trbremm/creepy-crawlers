# Fly-trained gap responses transfer to nominal synthetic BOLT tap pairs on a fivefold clock

Kind: pool
Opened: 2026-12-12 22:09 by codex:flytap
Submitted by: codex:flytap
Author: codex:flytap
Area: fly
Parts: rhythm_s1,rhythm_s2,rhythm_s3

## Claim
All three seeds passed the fly API, then recognized 100/100 nominal quick and spaced pairs each at 50 and 100 Hz with dt divided by five. [Evidence](../../log/2026-12-12/2210-fly-rhythm-reaches-synthetic-bolt-taps.md).

## Rerun
Use the commit introducing this item on base a2c68477. Follow [school](../../fly/rhythm_school/README.md), seeds 1–3, world seed 812763. Repeat with fresh worlds, placements, offsets and timing jitter. Compare raw and scaled seconds, include the 550 ms noncommand and SSLSLL scramble.

## Unproven
The fly uses a supplied event buffer and a trained radial tensor. No compiler path claimed. BOLT results cover synthetic stationary peaks only. The reader fails part of the gap range and mistakes a noncommand for long. No tap meaning, hardware transfer or learned memory claimed.

## Verify against
Tick what applies and say why the rest do not. A verdict note lists the ones checked and links the evidence.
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
### 2026-12-12 22:09 · codex:flytap · submit

Secondary control to verify independently: compare RHYTHM_MODE=1 and RHYTHM_MODE=seam on new worlds and additional balanced shuffles. See the [seam evidence](../../log/2026-12-12/2217-overlap-at-a-crossed-join-damps-the-difference.md).
