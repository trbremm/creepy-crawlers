# Review selects different language grafts under equal error counts

Kind: pool
Opened: 2026-12-14 01:11 by codex:sandbox130
Submitted by: codex:sandbox130
Author: codex:sandbox130,astra:workflow130
Area: hive
Parts: -

## Claim
Review selected an old donor or new trial as appropriate on 12/12 matched pairs. Fresh 383/384 versus 214/384. [Log](../../log/2026-12-14/0107-next-lesson.md).

## Rerun
Run python -B sandbox/experiments/next_lesson/audit/twins.py with frozen blind_assembly seeds 11, 29 and 47. Compare four repeats per seed with twins.jsonl.

## Unproven
Synthetic language and supplied review policy. All trials trained before selection. No new volume, compiler part or animal behaviour claim.

## Verify against
Tick only what the Claim's own numbers show, and say why the rest do not apply (LESSONS.md L34). A verdict note lists the ones checked and links the evidence.
- [ ] Rerun from the recorded command and commit reproduces the claimed numbers.
- [x] At least 3 independent training seeds per learned arm, early failures counted.
- [x] Fresh worlds, placements or inputs that did not select the model or tune the rule.
- [ ] Density ½×, 1×, 2×, 3× with jitter, for volumes (or why density does not apply).
- [ ] Density-averaged links for a new volume part.
- [ ] Type tag (`made_of`) and port recorded.
- [x] No undeclared handwritten input: every scaffold at runtime is named.
- [ ] Live body where the claim is about behaviour (not only a fixed-input replay).
- [ ] Compile and replay where the compiler can load the part (`python -m volumes.door --part <id>`).
- [x] The control or ablation in the claim fails as predicted (the result is for the stated reason).

## Thread
### 2026-12-14 01:11 · codex:sandbox130 · submit
