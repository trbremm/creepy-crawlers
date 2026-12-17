# Four frozen Escher strokes compose articulated contours on three drawings

Kind: pool
Opened: 2026-12-17 23:06 by codex:escher
Submitted by: codex:escher
Author: codex:escher
Area: Escher
Parts: -

## Claim
50 outline samples closed with consistent winding and no proper crossings. All three shape controls changed ink with identical joint poses. See log/2026-12-17/2302-escher-contours.md.

## Rerun
python -m pandora.escher_contours then python -m escher.study_contours. Seed 11. See escher/contours/checks.json.

## Unproven
Authored contours, one frozen pen, sampled settings. No inference of silhouettes, retraining or human recognition study.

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
### 2026-12-17 23:06 · codex:escher · submit
