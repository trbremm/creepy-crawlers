# One hidden lone neighbour can invalidate seven inferred HighLife swaps

Kind: pool
Opened: 2026-12-17 21:57 by codex:schools1217
Submitted by: codex:schools1217
Author: codex:schools1217
Area: playground/highlife
Parts: -

## Claim
For each lone outer neighbour, 511 shared labels admit all 28 outer swaps. Reveal its flipped answer and only 21 remain. See [the comparison](../../log/2026-12-17/2157-swap-witness.md).

## Rerun
python -m unittest playground.highlife.test_witness using the infer function from f1990e4f. Enumerate 512 patches and hide each of eight singletons separately. Hide the empty patch as a fixed point control.

## Unproven
A finite counterexample with a supplied asymmetric rule. No live play, learning, seed or density claim.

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
### 2026-12-17 21:57 · codex:schools1217 · submit

