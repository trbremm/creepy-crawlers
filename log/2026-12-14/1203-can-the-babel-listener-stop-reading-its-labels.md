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

### The last label is sometimes decisive

With **00001** (oldest first), three zeros already rule out buying. With pulse 1 the door is 0 for every completion of 000. With pulse 0 it takes two more reads. Now 00000 chooses door 0 and 00001 chooses door 1. Try `python -S -m lazy_history.study` at the repository root with Node 22. In [results](../../lazy_history/results.json), paths show fresh slot fetches before/after buy for (reply, pulse, pad) from 000 through 111. The slash marks the boundary.

The first control clamped e to zero. Seven purchases changed, including 00111 to 00110. Every fixed four-slot choice misses at least seven purchases in 32 even with its own best decoder. [controls](../../lazy_history/study.py) groups histories by visible bits and sums minority counts in each bucket. The five-slot baseline is exact. Restoring e, the same [trees](../../lazy_history/gene.json) with eager or on-demand access give the compiled child's buy and door on all 256 cases. The scheduler calls ask only on the 120 purchases and always calls pulse after that decision.

| Uniform cases | Slot fetches across both decisions |
|---:|:---|
| 16 | abc |
| 120 | abcd |
| 120 | abcde |

Across 256 turns, 1,104 fetches before reply and 24 more for door make 1,128 against 1,280 eager. Mean 4.40625, worst 5. All 1,904 tree pin requests still execute, 776 hitting the turn cache. The ordering is fixed and only stopping changes. No claim about fewer stored labels, volume operations, energy or latency.

[External compiler and reader](../../lazy_history/listener.mjs) use Ouroboros grow on a complete binary table from `babel_listener.listen.grow(graft_search/child.json)`. One buy tree and four door trees indexed by received reply or pad and pulse. The host supplies ordered columns, folding, dispatch, getters, and cache reset. No fitted model or new volume. The dial inspired access only (read, not tested). The data cover all inputs used for compilation, so this is equivalence.

[probe](../../lazy_history/probe.mjs) separately runs one new 257-turn schedule, seed 19714, with a handwritten shift on reported feedback using last door XOR miss, otherwise holding. For both pads all histories and decisions match `label_feedback.stages.split` on the memory genome. Each pad gives 111 buys and 1,098 of 1,285 possible fetches. Raw requests differ (1,655 vs 1,994), even though distinct fetch counts agree. Schedule and truth are external. This checks recurrence on a fixed sequence, not a live body or a cheaper memory update.

Stopped on the decisive replay at 12:06 CET, about five minutes including isolation. One worker made the judgments. No fresh reader or independent say-back. [Pool lead](../../debt/pool/2026-12-14-babel-question-trees-inspect-1128-of-1280.md) for #176. Next card for the compiler team, `python research.py start "Can the staged listener skip actual selector operations while retaining delayed feedback and the same paid decisions?" --by codex:listener`

<!-- came back -->
**Came back.** Each clause of the card ([card](1203-can-the-babel-listener-stop-reading-its-labels.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | can you preserve the Babel listener's buy and door with fewer inspected labels using a genomic question tree? | listener.mjs listen and results.json uniform |
| 2 | Compare all 32 histories | results.json paths and fixed_buy_errors |
| 3 | replies | probe.mjs trial events and study.py answer |
| 4 | pulse | 00001 with pulse 0 vs 1 above |
| 5 | both pads | study.py check_trace and results.json by_pad |
| 6 | No training | listener.mjs compile from all answers |
| 7 | Stop on decisive result, failure or time | Decisive replay at 12:06 CET |
<!-- /came back -->
