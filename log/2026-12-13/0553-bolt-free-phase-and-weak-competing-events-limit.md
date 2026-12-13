## 2026-12-13 05:53 — BOLT free phase and weak competing events limit overrides

Parent audited 108 starts, 324 branches, 260 ordinary returns, 132 eligible and 28/20/3 rescues with no losses. The 40 ms split was 4/4 eligible failures rescued on seed 1 slick and 16/31 on seed 3 slick. Either missing knock packet removed every override.

Challenge. Are the gains dependent on exact phase and the absence of competing events? Verdict. Yes. Clean pairs fired on only two gaps in one phase. Weak unrelated events created false brakes on genuine singles and improved some paired endpoints before the second tap was even observed. That is not evidence of better repeat recognition.

Fresh 24 fixtures (three seeds, two floors, four bearings and four noise worlds reused across seeds/floors). Genuine first tap tick 105, .235 g. Sweep independent gaps 40 through 49 and all five absolute host phases. A competing condition adds body x acceleration -.075 g at tick 145, +.075 g at 150 regardless of true gap. Both pilot and reader see the disturbances. No physical push. Each impulse alone is below the frozen edge boundary. Their sampled difference can exceed it. Every host phase uses the unchanged 100 ms reader, two consecutive positions, 8 mm gate and a single 100 ms opposing hold. Normal local steering continues when there is no override. This assumes a functioning local fallback and privileged 20 ms pilot. Simulated latency 20,40,80 ms from sample to execution. Exact tap labels enter scoring and the diagnostic comparison only.

Pairs each provide 1200 phase histories. Negative projection 80 ticks after second knock counts as success. Ordinary 990 successes in each grid. The separate timing reference injects the actual second event time into the same progress gate. Count only those branches where that hypothetical intervention would rescue an ordinary failure. It is an opportunity reference, not a sensor or a bound on all possible actions.

| Pairs | Delay ms | Gains / losses | Distinct fixtures gaining / losing | Reference opportunities | Missed by reader |
| --- | ---: | ---: | ---: | ---: | ---: |
| Clean | 20 | 5 / 0 | 5 / 0 | 155 | 150 |
| Clean | 40 | 5 / 0 | 5 / 0 | 105 | 100 |
| Clean | 80 | 0 / 0 | 0 / 0 | 10 | 10 |
| Competing | 20 | 26 / 2 | 5 / 2 | 150 | 129 |
| Competing | 40 | 21 / 4 | 5 / 3 | 95 | 86 |
| Competing | 80 | 10 / 4 | 4 / 3 | 10 | 8 |

Clean 48 exact event pairs and 32 requests from 16 fixtures, phase zero gaps 40 and 45 only. The 155 reference opportunities are 31 distinct fixture/gap outcomes counted once per phase, from five fixtures. All five fixtures had at least one missed opportunity. Across all histories the 20 ms rule improved mean retreat by .315 mm. No gain for gaps 41–44 or 46–49.

Competing 143 requests from 16 fixtures. Of these 28 occurred at true repeat, 51 one to four ticks later, and 64 earlier. The 20 ms gains split 5, 5 and 16 respectively, with both losses from late requests. At 40 ms the split was 4, 1 and 16, with four late losses. At 80 ms it was 1, 1 and 8 with four late losses. Early refers to capture even if delayed actuation subsequently overlaps a knock. Do not equate any temporal overlap with causal recognition. No commanded brake tick pushed with x motion, yet some final decisions worsened.

Singles scored positive approach at tick 230. Single alone and single plus one weak +.075 g disturbance had zero false requests out of 120 phase histories each. Single plus both impulses produced 16/120 false brakes from 16 distinct fixtures. All ordinary and overridden singles still approached, but mean approach decreased 1.59, 1.66 and 1.83 mm across all 120 histories at the three delays.

Run node volumes/bolt_pascal/async_cue.cjs NEW.json and node volumes/bolt_pascal/check_async_cue.cjs NEW_REPORT.json. The checker reads results/async_cue.json. Matching first-command histories and wheels reuse the exact same continuation. The simulator checks untouched prefixes, action timing and duration. Results/async_cue_check.json in the same folder includes phase and gap totals. These are matched simulations, not occurrence rates or measured host behavior.

Next question. Does a causal directional check using only available host samples reject conflicting accelerations without sacrificing the five clean rescues? Challenge with disturbances parallel as well as perpendicular to the first knock. Keep a single-tap false-brake count, and report precisely which phase losses remain impossible to recover without a different sensor.
