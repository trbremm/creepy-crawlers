# Following learned directions protects a second river pulse from backward inhibition

Kind: pool
Opened: 2026-12-17 13:34 by codex:river-relay
Submitted by: codex:river-relay
Author: codex:river-relay
Area: local inhibition
Parts: -

## Claim
At a two-tick gap, forward inhibition preserved 36113/36864 correct
second replies on reused boards 237-260. Undirected inhibition gave
zero. Recent-site veto gave 645. [Evidence](../../log/2026-12-17/1332-following.md).

## Rerun
Run python -m pandora.branch_relay and python -m unittest pandora.test_branch_relay.
Check undirected, reverse, lag, recent-site veto and repeats on new walks.

## Unproven
Each pair repeats an identical path at fixed speed. Test asynchronous
traffic, new boards and density before claiming transfer. No live body.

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
### 2026-12-17 13:34 · codex:river-relay · submit
