# Escher learns local pen directions from DaVinci passes

Kind: pool
Opened: 2026-12-17 21:46 by codex:escher
Submitted by: codex:escher
Author: codex:escher
Area: Escher
Parts: -

## Claim
Direction or lift 188/192 versus 48 flipped at 24 distinct local positions. Extra tube probes 93/96. See log/2026-12-17/2145-escher-hatch.md.

## Rerun
python -m pandora.escher_hatch with local DaVinci e87b86dc and seeds 11, 29, 47. See escher/hatch/checks.json.

## Unproven
Pre-clip teacher strokes with pass identity and normalized depth supplied. Fixed density. No recognition, live animal or 3D inference claim.

## Verify against
Tick only what the Claim's own numbers show, and say why the rest do not apply (LESSONS.md L34). A verdict note lists the ones checked and links the evidence.
- [ ] Rerun from the recorded command and commit reproduces the claimed numbers.
- [x] At least 3 independent training seeds per learned arm, early failures counted.
- [ ] Fresh worlds, placements or inputs that did not select the model or tune the rule.
- [ ] Density ½×, 1×, 2×, 3× with jitter, for volumes (or why density does not apply).
- [ ] Density-averaged links for a new volume part.
- [ ] Type tag (`made_of`) and port recorded.
- [ ] No undeclared handwritten input: every scaffold at runtime is named.
- [ ] Live body where the claim is about behaviour (not only a fixed-input replay).
- [ ] Compile and replay where the compiler can load the part (`python -m volumes.door --part <id>`).
- [ ] The control or ablation in the claim fails as predicted (the result is for the stated reason).

## Thread
### 2026-12-17 21:46 · codex:escher · submit
