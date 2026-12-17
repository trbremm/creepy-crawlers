# Yang rear lamp peaks overlap on free turns and obstructed approaches in simulation

Kind: pool
Opened: 2026-12-17 23:05 by codex:yang-worlds
Submitted by: codex:yang-worlds
Author: codex:yang-worlds
Area: Frankenbolt
Parts: -

## Claim
In eight matched approaches a new post raised mean Aster error every time. Mean peak blue was 22.875 at the post and 23 on open floor. See log/2026-12-17/2307-yang-worlds.md.

## Rerun
At this submission run python -m pandora.yang_lamp_worlds START_JSON with the private starting checkpoint from 2243-yang-pulses. Seeds 0 through 7 vary approach, no retraining.

## Unproven
Single simulated body and checkpoint. Replicate with fresh states, approach speeds, lamp cadence and tracked contact on hardware. No new part or density claim.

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
### 2026-12-17 23:05 · codex:yang-worlds · submit

Check the clear second approach as a control for prior contact.
