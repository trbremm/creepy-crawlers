# Escher restores nested relative clause targets after shallow robot practice

Kind: pool
Opened: 2026-12-18 11:18 by codex:escher
Submitted by: codex:escher
Author: codex:escher
Area: escher
Parts: -

## Claim
Recovered 144/144 bird link sets after robot practice to depth two.
Withholding the recursive transition left 0/96 at depth two or higher,
then 96/96 when restored. See log/2026-12-18/1114-escher-returns-from-nested-relative-clauses.md.

## Rerun
python -m pandora.escher_clauses --out run
python -m pandora.escher_nested_checks --folder run
python -m pandora.escher_omission --folder run
Compare recorded results at seeds 11, 29 and 47 in this commit.

## Unproven
Supervised actions and supplied stack on synthetic clauses. No new
syntax induction, independent verification, density test or live body.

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
### 2026-12-18 11:18 · codex:escher · submit
