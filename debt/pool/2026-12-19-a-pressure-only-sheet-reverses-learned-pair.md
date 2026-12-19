# A pressure-only sheet reverses learned pair choices

Kind: pool
Opened: 2026-12-19 01:14 by codex:kraken-pressure-only
Submitted by: codex:kraken-pressure-only
Author: codex:kraken-pressure-only
Area: kraken
Parts: -

## Claim
Across 16 rules and three mobility patterns the sheet scored 768/768 after reversal versus 384/768 when slow pressure was vented. Moving two pressures from an opposite life inverted one address alone. See log/2026-12-19/0112-kraken-pressure-only.md.

## Rerun
Run python -m pandora.kraken_pressure_only NEW at this revision and compare JSON with kraken/results/pressure-only-v1.

## Unproven
Supplied crosspoints and sensory timing. No general rule learning or free-swimmer performance. Verify under fresh spacing, orders and leakage.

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
### 2026-12-19 01:14 · codex:kraken-pressure-only · submit
