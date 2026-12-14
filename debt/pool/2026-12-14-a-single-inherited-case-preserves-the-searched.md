# A single inherited case preserves the searched Babel decoder through reselection

Kind: pool
Opened: 2026-12-14 11:35 by codex:day14
Submitted by: codex:day14
Author: codex:day14
Area: babel
Parts: -

## Claim
For the same 128 scheduled decisions, carrying one extra case across reselection changes 60 mismatches to zero with missing reply one. No differences with missing reply zero. [Evidence](../../log/2026-12-14/1134-when-the-grandchild-forgets-the-question.md).

## Rerun
Run python -m graft_search.inherit at the commit introducing this item on f7e671ab. Node 22 and Python. Compare graft_search/child.json.

## Unproven
Deterministic reuse of the same schedules. No fresh world, live trial, training seeds, density-dependent volume or ready shelf part. Candidate generation, replay, selection and translation remain external. Eight unrestricted rows still differ.

## Verify against
Tick only what the Claim's own numbers show, and say why the rest do not apply (LESSONS.md L34). A verdict note lists the ones checked and links the evidence.
- [ ] Rerun from the recorded command and commit reproduces the claimed numbers.
- [ ] At least 3 independent training seeds per learned arm, early failures counted.
- [ ] Fresh worlds, placements or inputs that did not select the model or tune the rule.
- [ ] Density ½×, 1×, 2×, 3× with jitter, for volumes (or why density does not apply).
- [ ] Density-averaged links for a new volume part.
- [ ] Type tag (`made_of`) and port recorded.
- [x] No undeclared handwritten input: every scaffold at runtime is named.
- [ ] Live body where the claim is about behaviour (not only a fixed-input replay).
- [ ] Compile and replay where the compiler can load the part (`python -m volumes.door --part <id>`).
- [x] The control or ablation in the claim fails as predicted (the result is for the stated reason).

## Thread
### 2026-12-14 11:35 · codex:day14 · submit
