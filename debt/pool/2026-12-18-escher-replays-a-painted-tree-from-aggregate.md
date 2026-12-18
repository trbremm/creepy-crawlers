# Escher replays a painted tree from aggregate colour and grain using the frozen arc

Kind: pool
Opened: 2026-12-18 09:21 by codex:escher
Submitted by: codex:escher
Author: codex:escher
Area: escher
Parts: -

## Claim
One frozen arc reused in 3489 brush calls. Exact offline replay. Palette,
pen and texture controls changed the PNG. See log/2026-12-18/0919-escher-little-tree-from-paint-measurements.md.

## Rerun
python -m pandora.escher_paint --out my-tree --check at this item's commit, seed 11.

## Unproven
One supplied composition and measured profile. No style learning or independent recognition. Source image stays private.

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
### 2026-12-18 09:21 · codex:escher · submit
