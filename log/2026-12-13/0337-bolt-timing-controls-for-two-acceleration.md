## 2026-12-13 03:37 — BOLT timing controls for two acceleration samples

Parent regrouped the 164 closely matched pairs from 0322. The lower acceleration reading ordered 102 immediate improvements and only 77 endpoint improvements. Recount confirmed 319 returns on 144 retries vs 321 on 264. Weak evidence for spending more. Challenge. Does a two-sample mean add value or merely shift the time of measurement?

Verdict. The mean did not beat the 80 ms reading alone. The earlier reader recovered more crossings naturally while the current 100 ms reader gained the most continuous retreat. Keep the current one-sample baseline. No result here proves a second sample is useless to all readouts.

Use the same pilot repeat trigger at 20 ms, original eligibility, identical 100 ms second-slot half action and current locator sign in all arms. Only the signed acceleration feature varies. Early is 80 ms, current is 100 ms and mean averages them. All decisions wait until 100 ms. Thresholds fixed before the fresh grid from the previous 432 development observations gave exactly 144 natural requests per reader on development. Cuts in g were .01676114, .02214106 and .01744328 respectively. No fitting on the new packets.

36 fresh starts, 24 eligible across eight seed, floor and angle configurations with three noise streams each. Seed 2 had no eligible requests. Each start reuses 18 scenarios. No shove or either sign ending at 80 or 100 ms with duration 20 or 60 ms, crossed with delivered and dropped first actions. Initial return count 328/432. The same nine starts in three configurations supplied every natural rescue across all readers. These are correlated comparisons and neither the timing nor strength was independently crossed with seed.

| Natural choice | Retries | Rescues | Returns | Mean extra retreat mm | Rescues by shove end 80 / 100 / none |
| --- | ---: | ---: | ---: | ---: | --- |
| Early | 156 | 20 | 348 | 1.968 | 8 / 9 / 3 |
| Current | 170 | 16 | 344 | 2.248 | 8 / 6 / 2 |
| Mean | 158 | 18 | 346 | 1.955 | 8 / 7 / 3 |

Zero lost base returns or wrong-way ticks in all natural arms. Mean improved no start vs early, tied 22 and trailed two. Vs current it improved two, tied 21 and trailed one. The incremental earlier-sample effect was concentrated on shoves ending at decision time.

Exact budget control. A pre-shuffled 18-episode block per start with all 18 cyclic rotations. Give each reader six retry tokens per block. A preferred retry consumes a token if one remains. When remaining slots equal remaining tokens the controller must spend now. No ranking by future observations. The following are means over rotations, not independent events.

| Equal budget | Retries | Forced | Blocked | Rescues | Wrong ticks | Mean extra retreat mm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Early | 144 | 27 | 39 | 11.89 | 6.11 | 1.613 |
| Current | 144 | 9 | 35 | 11.17 | .33 | 1.767 |
| Mean | 144 | 22 | 36 | 11.44 | 4.83 | 1.624 |

No lost base returns. Each arm spent 1800000 extra squared motor units per wheel. Every wrong-way tick came from compelled actions since no natural positive had one. Mean beat either single sample in four starts, tied 15 and trailed five in each paired comparison. This rationing can manufacture errors and is solely a diagnostic comparison. The earlier and joint readers would require a newly exposed 80 ms sample or faster capture. No host feasibility or physical result. Even the current reader uses the privileged 20 ms pilot to trigger and steer.

Run node volumes/bolt_pascal/timing.cjs NEW.json and node volumes/bolt_pascal/check_timing.cjs NEW_REPORT.json. The checker reads results/timing.json, validates every reader decision from the original packet pair, checks the quota, and provides detailed per-start and per-configuration tables in results/timing_check.json. Continuous mm fields in the raw totals are sums divided by 432 for the table here.

Next question. Does a single causal 80 ms capture remain useful when shove time is independently varied across the entire first hold and arrival jitter breaks the exact alignment? Compare the current reader on paired starts without compelling a retry. Determine whether the proposed earlier value can even be delivered before the decision before changing the runtime port.
