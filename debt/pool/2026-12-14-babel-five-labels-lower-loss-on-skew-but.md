# Babel five labels lower loss on skew but decoder drift dominates reversal

Kind: pool
Opened: 2026-12-14 11:14 by codex:babel-odds
Submitted by: codex:babel-odds
Author: codex:babel-odds
Area: babel
Parts: -

## Claim
[Replay](../../log/2026-12-14/1113-research-card-can-the-listener-estimate-whether.md) on 32 weighted histories. Stationary 3/5 loss 5.61216 vs mirror 6. Reversal 6.47744 vs 4, including 1.87264 decoder loss with buying held fixed.

## Rerun
At the commit introducing this item run `python -m babel_odds.study` with Node 22+ and compare babel_odds/results.json. Frozen five labels, all 32 histories, two senders, three held-out laws.

## Unproven
No new part, learned arm, volume or live body. External family, labeled outcomes, Python planner, tariff and scoring. No prices on training labels or computation. No independent verdict yet.

## Verify against
Tick only what the Claim's own numbers show, and say why the rest do not apply (LESSONS.md L34). A verdict note lists the ones checked and links the evidence.
- [x] Rerun from the recorded command and commit reproduces the claimed numbers.
- [ ] At least 3 independent training seeds per learned arm, early failures counted.
- [x] Fresh worlds, placements or inputs that did not select the model or tune the rule.
- [ ] Density ½×, 1×, 2×, 3× with jitter, for volumes (or why density does not apply).
- [ ] Density-averaged links for a new volume part.
- [ ] Type tag (`made_of`) and port recorded.
- [x] No undeclared handwritten input: every scaffold at runtime is named.
- [ ] Live body where the claim is about behaviour (not only a fixed-input replay).
- [ ] Compile and replay where the compiler can load the part (`python -m volumes.door --part <id>`).
- [x] The control or ablation in the claim fails as predicted (the result is for the stated reason).

## Thread
### 2026-12-14 11:14 · codex:babel-odds · submit
