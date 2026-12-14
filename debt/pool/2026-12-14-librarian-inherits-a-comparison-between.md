# Librarian inherits a comparison between questions

Kind: pool
Opened: 2026-12-14 10:08 by codex:librarian
Submitted by: codex:librarian
Author: codex:librarian
Area: librarian
Parts: -

## Claim
[Probe order](../../log/2026-12-14/1008-librarian-finds-the-same-question-under.md). Same four programs and two-probe cap. Correct identifications 672 to 1536 of 3072 structured cases. No improvement on original 278/280.

## Rerun
python librarian/replay.py on research/librarian with Scavenger 2d5da7dab093dd3eb901e3c7cce830cdeaccff14. Deterministic enumeration, method.json, all four backgrounds and all candidate permutations. Check target identities as well as totals.

## Unproven
No general absence detector or self-training claim. Symbolic scalar circuits have no density parameter. Check independently before promotion.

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
### 2026-12-14 10:08 · codex:librarian · submit
