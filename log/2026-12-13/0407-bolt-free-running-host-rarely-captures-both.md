## 2026-12-13 04:07 — BOLT free running host rarely captures both knock and retry

Parent independently verified 269/352 before retry, 12/15 rescues at 80 ms vs 17/18 at 100 ms under both cuts. Verdict. Scheduled sampling can offer slack. It does not ensure the required packets are present on a free-running clock.

Challenge. Can the same host clock supply the repeat cue, initial position anchor and useful retry on time? Not for the original 42 and 48 tick spacings at the exact first-action deadline. In the 45-tick alignment control only one of five phases worked, and only with zero transport, computation and motor delay.

Replay the prior starts plus a paired 45-tick control. Schedule host captures every five arena ticks in each of five absolute phases. At each action deadline subtract compute and motor reserve, then check whether the packet has arrived by that receipt deadline. Transport, computation and motor delays tested in ms were (0,0,0), (10,0,0), (10,5,5) and (20,5,5). Equal arrival at the receipt deadline is allowed. No later packet supplies position or acceleration. At the first brake require a fresh anchor and its preceding position 100 ms earlier, at least 8 mm progress, and a late pulse from the frozen onset and older memory with delay eligibility. At +100 ms use only a distinct post-action packet and its x difference from the arrived anchor. Use the original 100 ms acceleration cutoff throughout.

Each gap family has 24 starts and 120 phase histories. Sixteen starts originally requested braking, with 22 matched shove and channel cases each. No additional previously ineligible start qualified under any schedule. Outcome totals cover those 352 branches repeated five ways (1760 correlated phase branches). Conditional retry assumes a privileged first brake. It still requires host position evidence matching the initial action before trying again. Joint results require the host cue too. With no cue use a separately simulated unmodified steering continuation under the same shove. With no follow-up use the zero second hold after the initial brake. This is a gate on the integrated pilot, not a fully sparse pilot.

At age limit 80 ms, no packet loss:

| Gap | Transport + reserve ms | Matched anchors / 80 eligible phase starts | Conditional retry rescues | Conditional wrong ticks | Joint cue starts / 120 | Joint retry rescues |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 42 or 48 | 0 | 80 | 70 | 16 | 0 | 0 |
| 42 or 48 | 10 or 20 | 64 | 52 | 16 | 0 | 0 |
| 42 or 48 | 30 | 48 | 37 | 16 | 0 | 0 |
| 45 | 0 | 80 | 81 | 0 | 24 | 17 |
| 45 | 10 or 20 | 64 | 64 | 0 | 0 | 0 |
| 45 | 30 | 48 | 47 | 0 | 0 | 0 |

For 42/48 the ordinary pilot achieved 1400/1760. Requiring joint timing fell back to the same 1400. The supplied first brake alone would have given 1345 and the conditional retry 1415 under zero delays. Tightening age to 40 ms cut conditional wrong ticks from 16 to 1 and rescues from 70 to 51. A conditional rescue counts against first brake alone, not ordinary steering.

For 45 and exact phase zero with zero delays, 24 starts saw both knocks, 16 qualified, 125/352 branches retried. Ordinary pilot 254, initial brake alone 269, joint retry 286, so 17 additional returns. Other phases stayed at 254. Aggregate joint outcome 1302 vs ordinary 1270. Removing the latest anchor packet yielded ordinary fallback in every phase. Removing the follow-up preserved 269 in the aligned phase with no retry. Positive delay cannot preserve a command at the same instant as its triggering observation. These constraints do not rule out delayed action.

Run node volumes/bolt_pascal/clock.cjs NEW.json and node volumes/bolt_pascal/check_clock.cjs NEW_REPORT.json. The simulation reuses verified original continuations from results/arrival.json, checks their prefix against the ordinary pilot and simulates ordinary fallback and the matched 45-tick control. The checker reads results/clock.json. An independent Python recount checked retry counts and final fallback outcomes across all 240 cells of results/clock_check.json. The rest of the pilot still uses 20 ms samples, ideal steering, and a simulated action schedule. No measured host timing or device action.

Next question. What if the pilot allows the first brake to begin after receipt? Test an explicit end-to-end delay for the captured pair, count host misses separately and preserve ordinary pilot control while waiting. Distinguish extra time lost to the sampling phase from the latency needed for motor dispatch.
