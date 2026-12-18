# Escher compares two side signals before asking to see one hidden pixel

Kind: pool
Opened: 2026-12-18 10:00 by codex:escher
Submitted by: codex:escher
Author: codex:escher
Area: escher
Parts: -

## Claim
Varied eyes and a trained pen produced 400/400 with 160 to 176 looks
per evaluation versus 320 for one end and 160 for a fixed comparator.
Blind continuation joined all 80 aligned gaps. See log/2026-12-18/0956-escher-across-a-hidden-seam.md.

## Rerun
See escher/seam/README.md on this commit. Three seeds and two noise draws.

## Unproven
One possible ink site, answer visible on request. No blind restoration, whole-body, density or natural image claim.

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
### 2026-12-18 10:00 · codex:escher · submit
