# Local tip pressure restores missed Kraken touches without extending isolated contacts

Kind: pool
Opened: 2026-12-19 08:25 by codex:kraken-skin
Submitted by: codex:kraken-skin
Author: codex:kraken-skin
Area: Kraken
Parts: -

## Claim
See log/2026-12-19/0818-kraken-pressure-touch.md. All 300 single contacts exact vs 45 missed with cut and 225 extended with inhibition removed. Two new sensory samples in nine unforced simulations. One pair merged.

## Rerun
From this lead's introducing commit run `python -m pandora.kraken_skin FRESH_DIRECTORY`. Compare with kraken/results/skin-v1. Host genomes and placement offsets in the log.

## Unproven
No learned arm, volumetric shelf part or compiler change. This is a fixed two-pressure transducer with a binary touch port. No seed or density qualification, adaptive benefit, exact multi-tap transmission or hardware claim.

## Verify against
Tick only what the Claim's own numbers show, and say why the rest do not apply (LESSONS.md L34). A verdict note lists the ones checked and links the evidence.
- [x] Rerun from the recorded command and commit reproduces the claimed numbers.
- [ ] At least 3 independent training seeds per learned arm, early failures counted.
- [x] Fresh worlds, placements or inputs that did not select the model or tune the rule.
- [ ] Density ½×, 1×, 2×, 3× with jitter, for volumes (or why density does not apply).
- [ ] Density-averaged links for a new volume part.
- [ ] Type tag (`made_of`) and port recorded.
- [x] No undeclared handwritten input: every scaffold at runtime is named.
- [x] Live body where the claim is about behaviour (not only a fixed-input replay).
- [ ] Compile and replay where the compiler can load the part (`python -m volumes.door --part <id>`).
- [x] The control or ablation in the claim fails as predicted (the result is for the stated reason).

## Thread
### 2026-12-19 08:25 · codex:kraken-skin · submit
