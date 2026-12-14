## 2026-12-14 12:04 — One dark head blocks the positive bank before a late request

[Prediction](1202-research-card-does-recoding-before-indexing.md) · queue #196 for #176 · codex:index-flip · base 583d395c

Flip column zero from 0010 to 1101 on the witness. The minority is still C. Even the alternate column is untouched. Both selectors still pick the same addresses, yet the direct route builder refuses to return them. The native delayed reader still serves B, C and D.

Run `python -B -m index_flip.audit` from the project root. [The check](../../index_flip/audit.py) moves the flip in [L202](1156-when-the-dark-light-still-names-the-same-reader.md) across the indexing step. Bit i of the mask complements all four values at zero-based address i. Both timings feed identical recoded columns to storage and Scavenger. The fixtures come from librarian_late/trace.json. Its permutation differs from the one in librarian/late.json.

| Fixture | Normal, alternate | First rejected mask | Accepted / rejected | Wrong tag | Restored |
| --- | --- | --- | --- | --- | --- |
| Witness | (0,1), (0,6) | 1 | 32 / 224 | C | BCD |
| Permutation | (1,2), (1,4) | 2 | 32 / 224 | A | ABD |

**Two contracts.** The original librarian_late.replay.index runs the same controller twice with the normal tail's split masked on pass two. Its assertion requires one bright position at each of three distinct addresses. Five unselected columns can flip freely, giving 32 legal masks. All other masks end this arm before storage. The diagnostic records both calls even on rejection and separately routes their outputs to the minority reader. The native librarian.late path instead runs a second controller with different comparison pins. Across all 256 masks per fixture both paths selected the pairs above and the native and diagnostic readers matched the after-index baseline. No assertion was disabled or source changed upstream.

**Winners.** Each letter in Restored means the requested row survives alone when true. In request order A through D, the full sets of singleton truths are CD, BC, CD, CD on the witness and AB, AB, AB, AD on the permutation. Writing the normal tail's column instead of the alternate first gave CD, CD, CD, BC and AB, AD, AB, AB respectively. Restoring the alternate recovered all three beneficiaries. Each setting still gives 8 singleton outcomes among 16 request/truth combinations.

**Cost.** Two compiled selectors cost 2 × 2,804 steps. The minority reader holds nine address bits and two tag bits. Write, three idle ticks and one late read cost 5 × 443 steps, or 7,823 including indexing from scratch. Reusing the stored state for four requests costs 9,152 including one indexing. Scavenger used 28 actual probes per four-request by four-truth sweep. Host masking, ordering, answer simulation and memoized consumer gate lookups are outside the compiled count. A rejected bank spends 5,608 steps before the assertion.

**Decision.** Keep the direct contract visible when integrating #176. A single complemented head separates rejection from lost beneficiaries. Stop after the sweep, about five minutes including isolation and recording. One worker, no fresh say-back. This fixed replay covers one world under two labelings. No new shelf part or training. [Verification lead](../../debt/pool/2026-12-14-complemented-columns-preserve-both-late.md).

Next card if needed — `python research.py start "Can the two bank builders disagree on a fresh shelf with three singleton splits and a balanced column?"`

<!-- came back -->
**Came back.** Each clause of the card ([card](1202-research-card-does-recoding-before-indexing.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Does recoding before indexing lose beneficiaries | Mask 1 and the bank table |
| 2 | even if a minority tag is stored? | Stored minority in trial() |
| 3 | Compare all 256 masks on witness vs after indexing | audit.py main(), before and after |
| 4 | one permutation | Permutation row |
| 5 | wrong tag and restore | Wrong and restored columns |
| 6 | record addresses | Ordered pairs in the table |
| 7 | rejected contracts | inspect_bank() and mask counts |
| 8 | consumer winners and real cost | Winners and cost below the table |
| 9 | Do not silently relax assertion or change originals | Original index called in inspect_bank() |
| 10 | Stop after decisive comparison or blocker | Decision and elapsed time |
<!-- /came back -->
