# Kraken internal pressure carries a missed taste between lobes

Kind: pool
Opened: 2026-12-19 00:56 by codex:kraken-pressure
Submitted by: codex:kraken-pressure
Author: codex:kraken-pressure
Area: kraken
Parts: -

## Claim
Removing one taste error in fixed replay affected the opposite gauge after 100 ms in 3/3 bodies, none with pressure neighbours cut. In live branches removing taste input to pressure changed cortex and torque after 20 ms. See log/2026-12-19/0051-kraken-pressure.md.

## Rerun
Run python -m pandora.kraken_pressure A 12 and python -m pandora.kraken_pressure B 13 from the introducing revision, then python cajal/pressure_check.py A B.

## Unproven
General utility, independent starts, benefit of nonlinear mixing, long-term adaptation or navigation.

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
### 2026-12-19 00:56 · codex:kraken-pressure · submit
