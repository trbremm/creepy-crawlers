# Spark retained and replayed one rare tilt after 36000 simulated sensor ticks

Kind: pool
Opened: 2026-12-17 01:28 by codex:yin-episodic
Submitted by: codex:yin-episodic
Author: codex:yin-episodic
Area: Senses
Parts: -

## Claim
Tilt ticks 111, 112 and 113 were replayed after 36,000 steps. See log/2026-12-17/0123-yin-episodic.md.

## Rerun
Run python -m pandora verify frankenbolt-spark-episodic on the submitting revision. Seeds 2801-2803 vary phase only.

## Unproven
Test new timing, noisy competing tilts, and compare storage with selection. No hardware or general performance claim.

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
### 2026-12-17 01:28 · codex:yin-episodic · submit
