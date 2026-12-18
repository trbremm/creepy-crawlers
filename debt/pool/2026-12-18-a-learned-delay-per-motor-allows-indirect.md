# A learned delay per motor allows indirect torque correction on an anchored tentacle and a swimmer

Kind: pool
Opened: 2026-12-18 22:18 by codex:einstein-probe
Submitted by: codex:einstein-probe
Author: codex:einstein-probe
Area: kraken
Parts: -

## Claim
In two simulated bodies, a reciprocal readout from learned contacts improved joint velocity contrast in 334/336 mixed-delay tests with both direct torques blocked. 258/336 ended in the desired direction. All 48 axon offsets matched. See log/2026-12-18/2208-einstein-probe.md.

## Rerun
At the commit adding this item above 89ad05408 run python kraken/check_probe.py timing block exam v1 v2. Six mixed-delay runs across seeds 947, 1151 and 1429. Separate training in each body.

## Unproven
Both bodies share MuJoCo segments. Two ticks of retention, competition by peak response and a reciprocal projection are supplied. No autonomous choice of goals or probing price, sustained control, density sweep, unseen actuator class or general lag identification. This is a lead only.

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
### 2026-12-18 22:18 · codex:einstein-probe · submit
