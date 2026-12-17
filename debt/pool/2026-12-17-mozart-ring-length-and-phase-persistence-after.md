# Mozart ring length and phase persistence after a one-way valve closes

Kind: pool
Opened: 2026-12-17 12:40 by codex:card608
Submitted by: codex:card608
Author: codex:card608
Area: volumes
Parts: -

## Claim
[Mozart](../../log/2026-12-17/1238-mozart.md) seven-slice late phase
alignment across sender starts exceeded .8 in 4/6 clouds vs 0/12
detuned. Strict ongoing alignment after closure failed on fresh clouds.

## Rerun
Run python -m mozart rings --out first and repeat with --out fresh
--seeds 141 142 143. Use the commit introducing mozart/example/results.json
on codex/608-chorus. Compare midpoint with join and disconnected twin.

## Unproven
One frozen wave_invert_field_s2 checkpoint, density 1. Check new
geometries, part seeds and densities. No new part or creature claim.
Compare phase labels with shuffled histories before interpreting as memory.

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
### 2026-12-17 12:40 · codex:card608 · submit
