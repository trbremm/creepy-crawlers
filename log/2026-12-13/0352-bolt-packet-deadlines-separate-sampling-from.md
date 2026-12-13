## 2026-12-13 03:52 — BOLT packet deadlines separate sampling from retry choice

Parent independently reconstructed 20/16/18 natural rescues, 11.89/11.17/11.44 under quotas and 6.11/.33/4.83 wrong ticks only with mandatory spending. Challenge. Is the earlier reading better, or does it simply have time to arrive?

Verdict. In this fresh grid the nominal 100 ms reading rescued more when both arrived instantly. With positive delay on aligned samples only the 80 ms reader had slack. No general benefit of an earlier signal was established. Arrival time is a real constraint even in a perfect classifier.

Method. Pinned integrated pilot, zero and half retry continuations on identical packet prefixes. Fresh 24 starts, 16 eligible across eight seed/floor/bearing combinations. Seed 2 did not qualify. Each start crossed no push and an isolated +/- .035 g equivalent velocity increment at 20, 40, 60, 80 or 100 ms with both hidden delivery states. Thus 352 correlated branches. Original 269 returns. Conditional on a first request and its starting locator anchor, use only the chosen packet's progress sign and signed body acceleration at the frozen cutoff for that schedule. All recorded half continuations matched the required opposing sign. Crossing the cutoff with the same packet means the same action regardless of how long it took to arrive.

Capture equals scheduled offset plus signed jitter in arena steps. Arrival equals capture plus nonnegative transport delay. Decision at +100 ms, command held until +200 ms. Equality assumes no computation or actuator delay. A late reading is never accessed and the actual simulated zero-command continuation supplies its outcome. No forced actions. For nominal sampling with zero jitter:

| Transport ms | 80 ms schedule, arrival / returns | 100 ms schedule, arrival / returns |
| --- | --- | --- |
| 0 | 80 / 281 | 100 / 287 |
| 10 | 90 / 281 | 110 / 269 |
| 20 | 100 / 281 | 120 / 269 |
| 30 | 110 / 269 | 130 / 269 |

Every nonlate row below is invariant across tested delays up to its deadline. Each late cell had zero retries, 269 returns and no additional displacement. No strict losses or wrong-way retry ticks in any cell.

| Scheduled ms | Actual capture ms | On-time tested delays ms | Retries | Rescues | Starts with rescue | Mean extra retreat mm |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 80 | 60 | 0,10,20,30 | 146 | 13 | 5 | 2.606 |
| 80 | 80 | 0,10,20 | 90 | 12 | 4 | 1.781 |
| 80 | 100 | 0 | 97 | 17 | 4 | 2.059 |
| 100 | 80 | 0,10,20 | 150 | 15 | 5 | 2.734 |
| 100 | 100 | 0 | 127 | 18 | 5 | 2.686 |
| 100 | 120 | None | 0 | 0 | 0 | 0 |

The same 80 ms packet produced 12 or 15 rescues under the two original cutoffs. At fixed early cutoff, moving capture from 80 to 100 ms improved 12 to 17. At fixed current cutoff it improved 15 to 18. With zero jitter and transport the early rescues by no shove then 20,40,60,80,100 ms were 1,2,2,2,3,2 vs 3 in every group for the current reader. The six additional crossings came from two starts, five from world 178907 alone. All rescues came from five underlying starts. These scheduling cells are not fault probabilities or independent evidence.

Reproduce with node volumes/bolt_pascal/arrival.cjs NEW.json and node volumes/bolt_pascal/check_arrival.cjs NEW_REPORT.json. Checker reads preserved results/arrival.json and results/timing.json, verifies packet availability, action signs, identical thresholds, and all late fallbacks. Saved results/arrival_check.json contains all 24 cells and per-phase and per-start totals. Independent Python recount from raw packets verified retries, returns, wrong ticks and continuous gains in every cell.

Limits and next decision. Synthetic capture and transport only. No observed rate, jitter, calibration or delivery guarantee. The 20 ms pilot still supplies knock detection, aligned request time, initial action and steering. A 100 ms periodic host need not provide any sample at these offsets. Next test the latest actually delivered packet under a free-running host clock with a packet-age limit and no scheduled early sample. Keep trigger availability separate before interpreting retry-only gains as end-to-end performance.
