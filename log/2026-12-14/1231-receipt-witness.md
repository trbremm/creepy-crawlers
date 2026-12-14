## 2026-12-14 12:31 — Can a single contradiction pay for checking the other triples?

#202, continuing the [family card](1204-research-card-can-an-acquired-computational.md) for #176 at c952ed4ea974ad23490c2d9f5f8b4affbc84b033. Allocation here means deciding whether to extend one fit. Choosing the next experiment across families stays open.

**Prediction.** On this batch clock, if both panels agree at every real job, a passive answer is always right and the feedback keeps both candidates. Its net should be constant. An omitted job can introduce another return. Remember the first qualifying receipt locally. A single contradiction should justify checking all remaining triples. This assumes a fixed cost law. A noisy bill could also break constancy. [The midpoint](1222-spend-gate.md) misses changes. [Moving jobs](1213-moving-job-addresses.md) suggests always checking, while the [lazy reader](1207-can-the-same-decisions-pay-for-one-more-school.md) suggests stopping early. An unobserved omitted job could make a wrong address look safe forever.

**Freeze.** Reproduce the old missed payment on seed 38 swap 03 first. Then try seeds 50–61 with each view 00, 01, 02, 03. Compare price, never, always, and a handwritten contradiction scan on common batch logs and tests. Full 1,024 receipts versus a 32-row detector prefix with fit data unchanged. I expect at least one miss with 32, no false payments with either, and higher mean credit than always with full logs under equal views and half moved. Any missed move rejects perfect detection. Charge actual reads and early exits. Keep the ten-bit gene, eager actions, two prices and 100 repeats. Stop there. No borrowed price, fitted threshold, new adviser or test feedback.

**Result.** Run `node receipt_witness/replay.mjs` or append `--rows` to recreate [all 48 cases](../../receipt_witness/rows.jsonl). The first check reproduced the old seed 38 swap 03 miss, −523,134 for never or −523,211 with the old gate fee. The contradiction arrived at row 156 in that control.

Mean lifetime credit relative to price, rounded. Each seed has one intact view and three moved views of the same split. Equal views weights movement at 75%. Half moved weights each of the three swaps at one sixth.

| Rule | Intact | Moved | Equal views | Half moved | Ahead of price |
| --- | ---: | ---: | ---: | ---: | ---: |
| Price | 0 | 0 | 0 | 0 | 0/48 |
| Never extend | 333,816 | −281,862 | −127,942 | 25,977 | 12/48 |
| Always check four | 266,085 | 266,085 | 266,085 | 266,085 | 48/48 |
| Scan first 32 | 333,618 | −264,466 | −114,945 | 34,576 | 13/48 |
| Scan until contradiction or end | 327,224 | 265,523 | 280,948 | 296,373 | 48/48 |

Full scan extended on all 36 moves and no intact views. It saved 14,863 over always per case under equal views and 30,288 under half moved. If all jobs move, always wins by the scan cost. Three of the short scan's 35 misses had repeated qualifying receipts, 19 had one and 13 had none. No false alarms. Lack of a contradiction gives no assurance.

**Try rows 2 and 24.** Seed 50 swap 01 had no passive match by row 32. The first, 424 at row 50, conflicted with 1,424 at row 64. Paying to extend moved the choice from 123 to 023 and lifetime credit from −308,080 on the short scan to +224,178 on full. More surprisingly, seed 55 swap 03 saw **three matching returns of 420** in its first 32 receipts. At receipt 87 the fourth paid 1,420. Waiting that long flipped −292,551 to +301,739. A plausible constant can be wrong.

**Who pays.** Child nine's 2,474,986 reserve from the earlier batch family backs each alternative separately. Its lazy compiled reader supplied that reserve. Here [scan](../../receipt_witness/scan.mjs) is handwritten, using only the fitted 0110 comparison at inherited indices 123 and the child's observed panels, arm and net. No selector training or compiled detector. The shared [energy school](../../ouroboros/energy_school.mjs) samples, fits, decides eagerly and settles. The evaluator alone transforms views and scores outcomes. The ten-bit copy and 1,024 random receipts are charged once to each feature arm. Extending reuses that data and first fit, adding 67,731 to 33,851. Price costs 21,517. Held credit includes action costs at 200 and 1,200.

Scan units count initialization and output, two per row for arm and test, five per visited column for index, two bits, lookup and test. Each qualifying receipt adds a net read, an empty check and a write on the first or a read and comparison thereafter. Audit indices and counters stay outside the model. I checked arm, bit, lookup and net reads on all 96 scans with instrumented properties. The full scan cost 5,945–6,943 intact. Moved scans stopped at rows 25–228, averaging 88.3 rows and 562 units. The largest total bill of 103,069 left 2,371,917 before settlement. Every full-scan case beat price by at least 145,734, enough in this ledger for another such bill. No further fit spent that potential surplus here.

**Stop.** A contradiction rules out an intact address only under this fixed, noiseless cost law. It cannot locate the missing job. Small overlapping splits and repeated tasks are fixed-input replays. No live behavior or processor speed claim. Shelf lookup for ouroboros feature price found no other part. One worker, about six minutes including subtree setup, no fresh reader for this continuation. The regression in the replay keeps the prefix failure. Next question, untested

`python research.py start "Can a child detect that its receipt sample is too thin to trust a silent address check?" --by codex:receipt-witness`

<!-- came back -->
**Came back.** Continuing the [family card](1204-research-card-can-an-acquired-computational.md).

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Can an acquired computational capability improve the allocation of resources available for subsequent discovery? | Mean lifetime table, especially rows 2 and 24 of the replay |
| 2 | Can successful discoveries finance further useful investigation within an explicitly modeled computational economy? | Who pays, reserve, executed extensions and remaining headroom |
<!-- /came back -->
