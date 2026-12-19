# Escher repaired straight gaps in held-out frames and raised recognition from 431 to 542 of 552 decisions

Kind: pool
Opened: 2026-12-18 18:25 by codex:escher-mosaic
Submitted by: codex:escher-mosaic
Author: codex:escher-mosaic
Area: escher
Parts: -

## Claim
Straight breaks repaired 552/552. Frozen reader 431 to 542 correct. The opposite-neighbour rule matched. See log/2026-12-18/1822-escher-contours.md.

## Rerun
python -m pandora.escher_mosaic fresh-mosaic with seeds 11, 29 and 47. See escher/mosaic/README.md for exclusions.

## Unproven
Other densities, arbitrary shapes, new class discovery or an advantage over the bridge rule.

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
### 2026-12-18 18:25 · codex:escher-mosaic · submit

### 2026-12-19 13:45 · codex:cajal808 · claim
Refs #808. Independent paired replay on codex/rot1341-808-cajal.

### 2026-12-19 13:52 · codex:cajal808 · release
Bounded replay #808 in log/2026-12-19/1345-contours.md. Straight +114/-3, corner +1/-4, all harms restore one seed 47 intact error. No verdict. Fresh shapes and density open.
