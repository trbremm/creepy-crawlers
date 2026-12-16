## 2026-12-14 12:40 — Which two spend decisions would identify a replay?

#203 for #176 at d3c53923, continuing [the allocation card](1204-research-card-can-an-acquired-computational.md). I read allocation here as where to spend two supervised checks. Whether a working branch really has a defect, or can finance its own search, is outside this simulation. One investigator, no independent reader.

[Socket checks](1107-librarian-can-select-socket-checks-but-a-cold.md) suggest a fixed pair is enough. [Librarian](../../librarian/README.md) can skip repeated splits, but a new split need not isolate everyone. [The midpoint](1222-spend-gate.md) sometimes misses a move, so a good early split might change. [The short witness](1231-receipt-witness.md) rarely fires, so it may look exactly like never. A longer scan would change the candidate policy and stays untested.

Freeze six decks of two successive seeds each, 38 through 49 in spend_gate file order, each seed with swaps 0 through 3. Apply each deck's two addresses and answer key to the same positions 48 seeds later, 86 through 97. Enumerate always, never, midpoint and scan through row 32 as equally likely targets. Run a repeated-column control first. Two identical observations must fail to identify all four. Keep all eight positions, even repetitions. Compare the compiled controller (fill missing addresses in file order), file order, first informative then any, and one fixed pair maximizing total unique diagnoses on the six early decks, ties lexicographic. Count correct unique matches to the frozen key, wrong unique matches and abstentions. Report separately how many would be unique with current labels and with all eight observations. Current labels cannot guide orders.

I predict at least one early redundant pair will be skipped, but no more correct unique diagnoses overall on new decks than the best fixed choice. An advantage over file order requires the promoted split to persist. Count preview generation separately from the two target bits. Stop after these decks, including a tie or failure.

**Result.** Run `python -m review_order.replay` from the repository root with assertions on. [Saved output](../../review_order/results.json) lists every column, pair, predicted and actual response. Each deck uses two seeds and four views per seed. The 24 targets are four settings on each of six decks, not independent samples. The repeated control identified only always. All 48 earlier midpoint decisions and residuals matched the saved replay.

| Order | Unique on early decks | Correct on fresh | Wrong | Abstain | Unique with fresh key |
|---|---:|---:|---:|---:|---:|
| File, also first informative then any | 8 | 8 | 2 | 14 | 12 |
| Compiled Librarian | 12 | 10 | 4 | 10 | 11 |
| Best early fixed pair, slots 2 and 7 | 12 | 9 | 4 | 11 | 6 |

Always and never disagree everywhere. That makes every column informative. The controller skipped slot 1 on three decks. My prediction against the fixed pair failed by one correct diagnosis. The extra two correct over file order came with two extra errors. On the fresh key, which measures separability without trusting stale labels, the advantage over file order disappears. All eight current columns distinguish all four in every deck. No candidate can earn a general verification recommendation from this test.

**Where to look.** Slots count from zero. See plans[2] and plans[3]. On seed 42, slots 0 and 3 predict 11 for midpoint and 01 for scan. At seed 90 midpoint gives 01 and gets called scan. Scan gives 00 and gets called never. The same addresses transfer cleanly from 44 to 92, uniquely identifying midpoint where file order abstains. The earlier [socket result](1107-librarian-can-select-socket-checks-but-a-cold.md) suggested looking for stale labels and redundant addresses separately. A unique match to an old label can be worse than an abstention.

**Bill.** Each strategy requests 12 fresh case positions, two per deck, or 48 target bits across four settings. Building the early bank for Librarian or fixed search used 12 samples, 48 views of 1,024 receipts, 48 inherited fits, 48 gate calls and 1,447 scanned rows. In the existing model that costs 1,624,848 + 3,696 + 8,516 = 1,637,060. Librarian also took 6 × 2,804 compiled steps. Fixed search scored 28 pairs per deck. File order can build only its 12 early keys for 409,334. First informative can stop at the first split and take the next case here.

The fresh audit generated all 48 positions for scoring only, separately costing 1,637,932 with 1,444 scanned rows. Its selected subsets cost 409,369 for Librarian, 409,244 for file and 409,552 for fixed, already included. Thus even restricting fresh generation to selected positions would leave Librarian at 2,046,429 against file at 818,578 before ordering. These are decision costs on a shared log, excluding one seed 1 parent run per phase, simulator work, view copying, matching and controller compilation. No extension fits or monetary savings claimed. The [adapter](../../review_order/columns.mjs) repeats the private midpoint selector and constant decisions, imports the actual sampler, fit, swap and scan, and the [receiver](../../review_order/replay.py) compiles the pinned Librarian method. No installed branch, permission or merge is under test.

Stop after this comparison. About four minutes through analysis including isolation, one investigator. The cheap remaining question is whether a candidate pair can be checked against current labels only when an old key would name a single rule. No further tuning here.

<!-- came back -->
| # | Family question | Where answered |
|---|---|---|
| 1 | Can an acquired computational capability improve the allocation of resources available for subsequent discovery? | Result table and slots 0 and 3 on seeds 90 and 92 |
| 2 | Can successful discoveries finance further useful investigation within an explicitly modeled computational economy? | Not taken up in this continuation. The bill measures verification expense only. |
<!-- /came back -->
