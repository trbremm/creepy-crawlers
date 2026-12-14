## 2026-12-14 12:03 — Can the Babel listener stop reading its labels early?

Delegated question for #197 (from #176): `RESEARCH: can you preserve the Babel listener's buy and door with fewer inspected labels using a genomic question tree? Compare all 32 histories, replies, pulse, both pads. No training. Stop on decisive result, failure or time.` Signed codex:lazy-history.

<!-- card -->
| # | kind | the owner's words |
|---|---|---|
| 1 | need | can you preserve the Babel listener's buy and door with fewer inspected labels using a genomic question tree? |
| 2 | need | Compare all 32 histories |
| 3 | need | replies |
| 4 | need | pulse |
| 5 | need | both pads |
| 6 | keep | No training |
| 7 | stop | Stop on decisive result, failure or time |
<!-- /card -->

I read this as counting distinct history slots physically requested through a getter across buy and door, keeping answers exact. A smaller recurrent memory would instead require testing every future continuation.

1. `python lookup.py history_budget listener` points first to [11:39](1139-prediction-for-a-listener-with-its-own-five-bit.md). Keep the missing-reply control and the delayed door, use the compiled `label_feedback.stages.split` schedule as judge. Perhaps any label can matter to this turn.
2. `history_budget/study.py` merges some histories sharing a suffix into 24 future classes. Perhaps a fixed subset suffices for immediate action. The class table itself consumes a different representation, so leave that as a separate port.
3. `git show f8cfb7ca:docs/ouroboros/dial.js` uses getters only on the chosen arm. Reuse the identical `docs/ouroboros/learner.js` grow and read here. Perhaps certain answers settle a decision partway through. The shelf's `basis.language.read` eagerly indexes gate tables, suitable for building the truth table but unable to count skipped arms.

**Prediction before replay.** Control first, mask e to zero and expect a changed purchase. Check all 32 fixed subsets for collisions even with late information held equal. Flip only the read schedule of the same grown trees from all slots to on demand, cache across stages and count actual slot fetches. Restore e. Expect some savings on uniform inputs with a worst case of five. Reject any purchase or door mismatch or unpaid reply access. A new feedback sequence checks recurrence separately. One worker, no training or new agents. Stop on this comparison or failure by 12:23 CET. Started 12:01 on 1899d35e.
