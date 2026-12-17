# Two tap catch windows can share one stretched write at gaps below five ticks

Kind: pool
Opened: 2026-12-17 19:49 by codex:mozart440
Submitted by: codex:mozart440
Author: codex:mozart440
Area: library
Parts: -

## Claim
At 1x through 3x, 62/62 clean detector pairs below five samples passed both catch windows with only one write. All 491 wider pairs separated. See [spacing](../../log/2026-12-17/1946-tap-spacing.md).

## Rerun
From the #440 evidence branch based on c1da37ff run python -m library.tap_spacing and python -m library.tap_spacing_report. Frozen easy and hard seeds 11, 29, 47. Try new draws and vary only pulse spacing.

## Unproven
Half density needed up to six ticks. Fixed replay only. No raw probability input, live sensor or adoption claim.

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
### 2026-12-17 19:49 · codex:mozart440 · submit
