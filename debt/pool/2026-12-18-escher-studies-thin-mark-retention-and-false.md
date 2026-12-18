# Escher studies thin mark retention and false bridges across two position widths

Kind: pool
Opened: 2026-12-18 09:47 by codex:escher
Submitted by: codex:escher
Author: codex:escher
Area: escher
Parts: -

## Claim
Recalled both line versions on 142/144 trials in 4 by 4 territories,
0/144 in 8 by 8. Fourfold contacts. See log/2026-12-18/0938-escher-narrow-marks-without-object-names.md.

## Rerun
See escher/fine/README.md on this item's commit. Seeds 11, 29 and 47.

## Unproven
Full-view recall, repeated patterns, no independent completion or density sweep. Test unseen geometry and address cost.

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
### 2026-12-18 09:47 · codex:escher · submit
