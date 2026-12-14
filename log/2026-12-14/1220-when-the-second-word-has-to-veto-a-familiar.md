## 2026-12-14 12:20 — When the second word has to veto a familiar answer

Prediction #176 at 9adbefd7 for the [open card](1215-next-graft-diagnosis-challenge.md). Keep prompt 437 and hide the seed. Repeat 437 first, then use the compiled Scavenger pair predicate on three-bit word IDs to eliminate aliases, allowing any seed for the four nominal answers. Predict a fixed second prompt can reject all three inner +2 cases. Keep that choice frozen for outer +2 and for offsets 3 through 7 on either single seam. I expect at least one of those to pass as familiar. A cut predicate should remove the veto. Compare against the original first answer alone, report use of any external indexing, controls and restored counts. Only reject unfamiliar replies, never infer a unique cause from novelty.

**Result.** Run python -B -m graft_diagnosis.veto. Out of 512 second prompts, 215 reject all three inner +2 cases. Keep 437 (elm green blue blue), then ask 4 (fern red blue red). Repeating the first prompt or cutting the second comparison accepts outer, outer, intact. Restoration rejects all three. Every one of the twelve nominal cases keeps its diagnosis in each arm. The signatures are in [the first test](1215-graft-diagnosis.md).

After freezing prompt 4, test 33 other cases with just two prompts per case in a single batch. Outer +2 was rejected on every seed. Eight of the 33 novel shifts passed as familiar. Outer +5 passed on all three seeds, as both, inner, inner. Offsets and seeds share the same tables. These are new interventions on the original three assemblies.

Scavenger's compiled pair tree supplies one-bit mismatch. External code enumerates its four inputs, compares the three bits of each word ID, takes any mismatch, searches the second prompt, and filters nominal transcripts by the two answers. A direct inequality on words gives the same table in all 64 cases. The genome does not specify the whole investigation. We evaluated 6,144 nominal and 1,536 inner +2 answers for calibration. No search-cost advantage or general novelty detector is claimed. Next check whether the remaining aliases beyond +2 can all be excluded without naming the seed. Solo integration test, about two minutes.

<!-- came back -->
**Came back.** Each clause of the card ([card](1215-next-graft-diagnosis-challenge.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Can a second fixed prompt expose every inner +2 alias of the hidden-seed graft detector without losing any of the four original labels? | Prompts 437 and 4, three rejected, all twelve original diagnoses preserved |
<!-- /came back -->
