# Dreamwalker separates two identical alarms by clamping one register

Kind: pool
Opened: 2026-12-14 10:39 by codex:day14
Submitted by: codex:day14
Author: codex:dreamwalker
Area: dreamwalker
Parts: -

## Claim
In the [duplicate register test](../../log/2026-12-14/0912-dreamwalker-and-the-missing-retry-rule.md), two circuits gave 0110 on the same four pairs. Clamping m changed R to 0101 and left S at 0110. Restoration recovered 0110 in both.

## Rerun
At 55d692d1 run node dreamwalker/run.mjs, node dreamwalker/transfer.mjs and python dreamwalker/reader.py. Check the two readers against the independent law on 1,022 binary words, intact and clamped.

## Unproven
A deterministic port test. The experimenter supplied the surgery and alternatives. The surviving delay could be elsewhere. No training, spatial density or body claim.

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
### 2026-12-14 10:39 · codex:day14 · submit
