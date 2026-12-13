## 2026-12-13 04:22 — BOLT delayed dispatch separates host misses and pilot takeover

Parent reproduced 70 conditional rescues but only 1415 vs 1400 ordinary returns with 16 wrong ticks. Original gaps cannot place both peaks on a five-tick clock. Aligned phase 0 gave 254 to 269 to 286 in the earlier full shove grid. Challenge. Was the zero-latency requirement imposed by the experiment?

Verdict. Yes for captured cues. A delayed brake still helped when delivered after 20 or 40 ms. Waiting through a second hold could erase the benefit, even when retry beat holding zero. Delay never recreated a missed knock. Prefer a single delivered hold and prompt takeover in this small comparison. These cases exclude external shoves and do not estimate transport reliability.

In the integrated 20 ms pilot the brake observes the free-running host phase only. Capture times come from absolute packet ticks, never ground-truth onset offsets. Frozen body acceleration edge, older memory with 40–49 tick occupancy, and two consecutive rounded locator packets determine admission. Four clocks per slot are logged (capture, receipt, ready, motor execution). The implementation queues deterministic plans from captured packets. They cannot change any wheel until all latencies have elapsed. Fixed delivery order with no computation backlog. Ordinary pilot ran all the way to dispatch. Each hold lasts exactly 100 ms. Retry uses only the next sampled packet's progress and frozen signed acceleration, with no receipt label. The normal goal timer continues, without any extension when steering resumes.

All 120 original phase histories at gaps 42/48 missed the pair. All used ordinary pilot fallback. At gap 45 the aligned phase supplied 24 cues in 120 histories. Sixteen met the initial motion condition. All other histories stayed at ordinary control. The table counts only the same 16 aligned eligible starts, with no external shove, and measures origin returns at a fixed 80 arena ticks after the second tap. Ordinary returned 12. Masking both holds with zero commands returned 8 at every delay. Drop means the first request reached no wheel and zero command was applied, while the pilot recorded requested effort.

| Transport / computation / motor ms | Total | Delivered, one hold | Delivered, then zero | Delivered, conditional retry | Dropped, one hold | Dropped, then zero | Dropped, conditional retry |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 / 0 / 0 | 0 | 16 | 16 | 16 | 12 | 8 | 10 |
| 10 / 5 / 5 | 20 | 15 | 14 | 14 | 11 | 8 | 10 |
| 20 / 5 / 15 | 40 | 14 | 14 | 14 | 11 | 8 | 10 |
| 50 / 10 / 20 | 80 | 12 | 12 | 12 | 11 | 8 | 10 |
| 60 / 10 / 30 | 100 | 11 | 11 | 11 | 8 | 8 | 8 |

Delivered first-only gained mean retreat 13.38, 10.22, 7.23, 2.31 and .35 mm over ordinary as delay increased. At 20 ms it rescued three without losses. At 100 ms it lost one despite positive mean change. At 20 ms after a drop, retry gained two vs the extra zero slot and lost one vs immediate steering takeover. No two-slot conditional branch rescued a failed first-only endpoint in any delay group. Selecting immediate takeover only when the retry reader declined still gave 11 after a drop at 20 ms, equalling first-only in count.

Packets can become stale before action. The next host sample follows capture by 100 ms, so it reflects at most 100 minus total delay milliseconds of braking. Retry requests after delivery were 0, 0, 0, 2 and 11. At 100 ms the second packet was sampled before the first hold moved the body. Six wrong-way ticks appeared, all during second commands. No other group had wrong-way ticks. The dropped arm requested 11 retries at every delay.

Run node volumes/bolt_pascal/dispatch.cjs NEW.json and node volumes/bolt_pascal/check_dispatch.cjs NEW_REPORT.json. Inputs are preserved results/clock.json. Checker reads results/dispatch.json and verifies timing arithmetic, sampled progress, decisions, slot duration and exact agreement with 0407 no-shove endpoints at zero delay. The simulator checks ordinary prefixes until dispatch and identical first actions before second choices. See results/dispatch_check.json.

Limits. The surrounding pilot still uses 20 ms sensing and ideal steering. The brake is causal on the host stream but does not supply the rest of the brain. Delays are simulated, not measured. Next question. Does immediately yielding to steering outperform a retry when disturbances return? Include the same delays, both delivery outcomes and independently timed pushes. Require a second action to beat immediate pilot control, not just a second zero hold. Check whether enough time has elapsed for any response to be observable.
