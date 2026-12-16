# Frankenbolt learns when pressure warrants interrupting the same nine-tick act on a straight strip

Kind: pool
Opened: 2026-12-16 17:19 by codex:pain16
Submitted by: codex:pain16
Author: codex:pain16
Area: frankenbolt
Parts: -

## Claim
[Simulated nine-tick pressure gate](../../log/2026-12-16/1719-when-the-same-warning-calls-for-opposite.md). After the contingency swap, ring-first interrupted 32 harmful and six safe probes out of 32 each on the straight strip.

## Rerun
Branch research/frankenbolt-pain from 3832f20c. Run python -B -m pandora verify frankenbolt-pain/load and python -B frankenbolt-pain/audit.py. [Trace and primary commands](../../frankenbolt-pain/README.md).

## Unproven
Isolated port. No independent new worlds, density check, learned timing or physical test. The ring-grid order that won changed with the fixture.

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
### 2026-12-16 17:19 · codex:pain16 · submit
