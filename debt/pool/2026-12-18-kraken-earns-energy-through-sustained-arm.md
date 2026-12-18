# Kraken earns energy through sustained arm contact with edible pellets

Kind: pool
Opened: 2026-12-18 22:55 by codex:kraken-forage
Submitted by: codex:kraken-forage
Author: codex:kraken-forage
Area: kraken
Parts: -

## Claim
Original mouth 0/24. Version 8 acquired 46/72 meals across three swims versus 36 frozen. Calorie removal exhausted all three. At 64 lean offers, 0/3 learners and 3/3 frozen finished. See log/2026-12-18/2247-kraken-forage.md.

## Rerun
At the introducing commit run python -m pandora.kraken_feeding NEW. Append 7 to reproduce the original mouth comparison in a separate directory.

## Unproven
Resource levels and schedule were supplied. Test fresh timings, irregular prey, wider spacing, body density, and unassisted mouth delivery.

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
### 2026-12-18 22:55 · codex:kraken-forage · submit
