## 2026-12-13 04:38 — BOLT retries compared with held and live steering

Parent independently verified 0422 delivered first-only returns 16/15/14/12/11 vs ordinary 12, no retry rescues vs immediate steering across ten groups, and six wrong second-slot ticks at 100 ms delay.

Challenge. Does ordinary steering win solely because it can change wheel requests every 20 ms while a retry must hold for 100 ms? Verdict. No in these scenarios. Holding the first steering pair for all five ticks changed commands in all 480 comparisons but preserved exactly the same 357 successful crossings as live steering. A residual confound remains. Both steering arms have ideal pose when choosing that pair, instantaneous local dispatch and continued 20 ms internal state updates. Matching wheel cadence does not remove that information advantage.

Pinned integrated pilot, 16 aligned eligible starts reused, no push and a single .035 g equivalent x velocity impulse of either sign at tick 154 or 157, before or after the second packet at 155. All crossed independently with first-command delivery or drop and end-to-end delay 0,40,100 ms. That is 80 matched branches per row from only 16 underlying starts. Ordinary pilot remained in charge until first dispatch. The first 100 ms request, motion, and sampled evidence were identical across follow-ups. A drop applies zero at the wheels while the pilot tracks its own request. Brake uses only causal host samples, with frozen signed acceleration and displacement gate. No receipt, shove schedule, future state or pose in that decision. The pilot still handles knock response, heading and goals at 20 ms. Outcomes measured at the common repeat +80 tick horizon.

| First command and delay | Ordinary | Live takeover | Held steering | Zero | Conditional retry | Retry requests | Wrong retry ticks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Delivered 0 ms | 58 | 76 | 76 | 76 | 76 | 0 | 0 |
| Delivered 40 ms | 58 | 69 | 69 | 68 | 68 | 0 | 0 |
| Delivered 100 ms | 58 | 57 | 57 | 57 | 57 | 55 | 35 |
| Dropped 0 ms | 58 | 58 | 58 | 46 | 54 | 55 | 0 |
| Dropped 40 ms | 58 | 51 | 51 | 46 | 50 | 55 | 0 |
| Dropped 100 ms | 58 | 46 | 46 | 40 | 44 | 55 | 0 |

First-slot effect. Live takeover after the first request gained 29 and lost 20 vs ordinary. These totals combine constructed faults, not empirical probabilities. Benefits came from timely delivery. Delaying takeover with a second zero hold lost 24 and gained none against immediate live control. Conditional retry rescued 16 vs that zero hold but rescued none and lost eight vs either steering method. Mean retreat fell 3.20 mm compared with live and 3.42 mm compared with held steering. Held steering gained 0.22 mm on average over live.

Of eight losses, seven were idle reservations. When the retry gate declined, yielding immediately instead of sending zero would give 356/480 against 357/480 for either steering arm. This compares the same simulated histories up to the second decision. The single active loss was world 178904, no shove, dropped first with zero delay. Held steering [-19,-156] ended -0.059 mm, live -0.572 mm, and retry [-50,-50] +1.268 mm. The 35 wrong ticks all occurred when the second capture preceded any observable movement from the first request at 100 ms delay.

Run node volumes/bolt_pascal/bandwidth.cjs NEW.json and node volumes/bolt_pascal/check_bandwidth.cjs NEW_REPORT.json. The latter reads preserved results/bandwidth.json and writes a report like results/bandwidth_check.json. An initial assertion caught an unimplemented held-steering override. Fixed before the saved run. All saved branches check first wheel identity and constant hold, exact prefix agreement, matched plan packets, duration and prior no-push outcomes.

Next question. Does the first steering decision depend on exact takeover pose? Compare one held wheel pair from the same shelf controller using only the latest arrived position, speed and heading estimates against the paired ideal held decision. Separate stale steering information from actuator delay. Keep original pilot and sensor assumptions explicit, no hardware claim.
