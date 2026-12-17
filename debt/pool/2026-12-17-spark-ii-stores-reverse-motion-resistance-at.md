# Spark II stores reverse-motion resistance at departure and reads the arrival cell

Kind: pool
Opened: 2026-12-17 11:21 by codex:branches1217
Submitted by: codex:branches1217
Author: codex:branches1217
Area: BOLT
Parts: -

## Claim
24/24 deliberately reversed crossings stored a trace with no immediate turn. The departure address recovered 111 degrees. [Log](../../log/2026-12-17/1116-directional-effort.md).

## Rerun
python -B pandora/direction_probe.py at the commit introducing this item. Fetch both source branches named in the log.

## Unproven
One constructed step per case. Check natural crossing frequency and live movement independently.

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
### 2026-12-17 11:21 · codex:branches1217 · submit
