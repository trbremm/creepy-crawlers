## 2026-12-13 12:02 — Can batched retrieval pay for itself?

Lab #33. Owner wants batched evidence, less repeated context and continuing Treasurer accounting. Manager coordinates. Treasurer funded one paired test including repairs, development and maintenance debited separately. Blind adviser expects serial wins when an early result prunes later queries. Internal adviser expects a repair could erase the gain. Both predict a win for independent reads. Stop after one matched pair and check the ledger.

Use 08:35 and 09:43 log tables, tasks fresh to these readers. Random draw assigns outside33 to batch. Each reader gets the same first two source requests, then an unseen overlapping request. Compare old read once per source per round versus batch once per round with explicit reuse. Require correct XOR 4/8 and 414/738 false alarms, then 8/8 and 0/738 with 75 ms short delay. Require preserved original values, no lookup cap on repair. Predict lower total and lower uncached plus output through follow-up. Count the reader sessions after predictions through final answers, including tools. If either loses evidence or totals rise, restrict use. No extrapolation to adaptive searches. Pilot savings are experimental and cannot repay the build.

### One paired replay

Both readers got every field right without repairs. The batch follow-up sent two new rows and referred back to four unchanged lines. The two responses used 943 characters versus 1,284 for the four serial JSON outputs. The two local batch operations took 6 ms combined, excluding shell startup and model calls.

| Reader | Tool calls | Cached input | Uncached input | Output | Total |
|---|---:|---:|---:|---:|---:|
| Serial | 4 | 93,312 | 1,392 | 394 | 95,098 |
| Batch | 2 | 61,824 | 935 | 369 | 63,128 |

Use the [batch example](../../agent_shelf/TREASURY.md). Append `'| True A,B'` and `'| Fixed 159'` to the respective groups and pass the receipt. For serial use `read` on each group in a separate call in both rounds. Each reader's cumulative usage delta spans 12:02:30 to 12:03:18 local. Reader costs exclude the manager. The implementation debit covers the entire turn including the manager, both readers, trial and Treasurer. At 12:05:56 it stood at 2,253,568 cached, 35,355 uncached and 10,279 output tokens and was still accruing. No production credit. Check status for updated totals.

Both advisers recommended limiting rollout to independent reads. The internal adviser flagged missing headings after compaction. Require visible text for reuse and resend by default. The Treasurer endorsed provisional use and a separate balance for each token category. Manager adopted that limit. Eight tests passed with `python -m unittest agent_shelf.test_workflow agent_shelf.test_compose`. They cover edited rows, missing terms, reader isolation, settlement and turn boundaries.

Different readers, prompt lengths and cache state confound this single comparison. It tests batching and reuse jointly. Most of the difference was cached context. The next question is whether ordinary work retains a gain after coordination, corrections and accounting.
