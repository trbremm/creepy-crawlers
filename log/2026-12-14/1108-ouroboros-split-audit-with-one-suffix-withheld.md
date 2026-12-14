## 2026-12-14 11:08 — Ouroboros split audit with one suffix withheld


**#186.** The rebuilt comparison still matches direct inequality. Both can miss a state when the offered endings hide it.

**Replay.** At ccb96ae7fc54dc8be1eb14f875356f2f5dbd7b86 the learner, baseline runner, alarm, check and compiler sources compared unchanged from 607258de. Run `python -m ouroboros.check` and `python -m split_audit.check`. The latter reproduces [this trace](../../split_audit/replay.txt). Isolated deterministic reset queries, no live body or training. First cut smoke check had an invalid ad hoc oracle for words beginning with 1. Discarded it and reran cut with the encoded machine before baseline. On 00 it predicted 11 instead of 10.

**Baseline.** Both one-bit endings, 256 labelled two-state binary machines. Direct and rebuilt each passed all 256. The one-sided lesion passed 231 and unconditional merging passed 112. These are exhaustive original fixtures, with no independent holdout claim.

**Smallest witness.** Remove only ending 0 in an in-memory copy. Worlds 0 through 2 pass. In world 3 every word ending in 1 gives a final zero. Even the successor check sees no difference. Table construction asks 0 once and gets 1, but never asks 00. The single representative predicts 11 on 00 where both correct outputs together are 10. A shorter error is impossible because the table queries both actions from reset. Restore both endings and reset and history 0 split into two rows. All four reachable product edges pass.

**Relabels.** Swap state names including reset, action names including the withheld ending, or both on world 3. Only an action swap moves the first failing input to 11. Restoration passes in all four orientations. No sweep beyond the first witness for the changed policy.

**Boundary.** The JS host keeps the graph and supplies a reset-word callback. The learner caches final lamps. A hand-coded history search, offer list, representative selection and table builder surround the split port synthesized from four inequality labels. Full child and direct artifacts agree within each condition. After Node exits the original independent Python product compares the table and pick and digit compilations against the machine, including the first wrong bit. No volume or shelf readiness claim.

**Decision.** Verify the fixed-policy pool claim and stop. One worker, light CPU, about four minutes including isolation and review. No fresh say-back or separate Treasurer in this assignment. Next question for a future card is `python research.py start "Can the table builder flag an untested action before it merges histories?"`.

<!-- came back -->
**Came back.** Each clause of the card ([card](1108-research-card-does-reconstructed-disagreement.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Does reconstructed disagreement survive a different suffix policy? | Smallest witness and Relabels, split_audit/replay.txt lines 4–9 |
<!-- /came back -->
