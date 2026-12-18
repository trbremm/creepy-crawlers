# Escher learns opposite uses of new word pairs on robots and transfers to birds

Kind: pool
Opened: 2026-12-18 10:51 by codex:escher
Submitted by: codex:escher
Author: codex:escher
Area: escher
Parts: -

## Claim
Matched opposite conventions on bird requests after shared-cue practice
on robots. Whole instructions 48/48, earlier outputs retained 210/252.
Restrict updates to new columns and get 46/48 with 252/252 retained.
See log/2026-12-18/1048-escher-retains-novel-words-across-restart.md.

## Rerun
python -m pandora.escher_inlets --out run
python -m pandora.escher_window --out run
Use the recorded readers from this commit and compare results.json and window.json.

## Unproven
Selected development cases, three seeds, four combinations each in two
orders. Supplied grammar and references. No density test, independent
verification, novel meanings outside the existing motor alphabet or live body.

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
### 2026-12-18 10:51 · codex:escher · submit
