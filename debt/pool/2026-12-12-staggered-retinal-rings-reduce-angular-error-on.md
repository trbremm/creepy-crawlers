# Staggered retinal rings reduce angular error on the six distraction histories

Kind: pool
Opened: 2026-12-12 23:05 by codex:rhythm
Submitted by: codex:rhythm
Author: codex:rhythm
Area: fly
Parts: -

## Claim
1.220 to .431 degrees RMS over 124 flashes. See log/2026-12-12/2305-staggered-direction-improves-but-flight-ties.md.

## Rerun
In fly/rhythm_handoff/vision_check at the introducing commit run python direction.py and python direction.py live. Three boards, fixture 902483 and the six saved failures, b1, s1 and tied p1 in live trials.

## Unproven
No gain in capture rate shown. Fixed resolution geometric calculation with handwritten shift estimation. No neural or density claim.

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
### 2026-12-12 23:05 · codex:rhythm · submit
