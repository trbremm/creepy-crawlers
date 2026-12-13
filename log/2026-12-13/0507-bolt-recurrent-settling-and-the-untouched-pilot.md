## 2026-12-13 05:07 — BOLT recurrent settling and the untouched pilot comparison

Parent audit verified 43/64 retained with 56 pair changes, earlier shelf and sensor loss in 182007 at 100 ms drop and ideal steering's three gains and four losses vs 44 untouched returns. Challenge. Does recovery require privileged intermediate poses or is the shelf settling?

Verdict. Repeated updates from one arrived observation were sufficient to reproduce every ideal crossing decision on these runs. This does not justify adding a brake by default. On 64 fresh comparisons the untouched pilot achieved 48 returns, the repeated and extrapolated arms 46. Each gained three but lost five. The best reference with ideal held steering made the same mistakes against ordinary.

The 0454 sensor-only port consumes three packets captured at 2900, 3000 and 3100 ms. Quantized position and heading, measured acceleration, velocity and yaw rate by finite differences. A handwritten .25 m retreat goal opposes the aligned cue difference. Wakefulness one and gain .65. Choose the first held steering pair from an empty frozen ShelfController with no prior pilot state. One update, or three total at 40 ms dispatch and six total at 100 ms. Repetition reuses an identical input. Linear extrapolation advances estimated pose by 20 ms per internal step. The two multistep methods have the same number of updates and output deadline. No future measurements. Ordinary pilot still owns control before first dispatch and after the second hold, processes ideal observations and maintains its own controller internally throughout, and supplies privileged steering in the ideal reference only. The brake trigger is the aligned 100 ms packet reader. No claim about asynchronous cue coverage or a complete onboard brain.

Old 64 cases reproduced all saved ideal and single results. In world 182007 single [136,45] ended +.550 mm. Repetition [196,-51] ended -.270 mm, extrapolation [194,-53] -.308 mm, ideal [160,-42] -.356 mm. Prior single returned 42, both multistep variants and ideal 43, ordinary 44.

Fresh angles and noise, .225 g knocks. 16 of 24 starts eligible, none from seed 2. Four correlated delay and delivery combinations per eligible start, no external shoves. Direction crossing at repeat +80 ticks. Gains and losses compare directly with ordinary.

| Held pair source | Returns | Gained | Lost | Mean retreat change mm | Held effort | Overall effort |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ordinary untouched | 48 | 0 | 0 | 0 | n/a | 1253710 |
| Ideal | 46 | 3 | 5 | -1.569 | 81253 | 1232335 |
| One update | 44 | 2 | 6 | -1.319 | 68641 | 1195230 |
| Repeated | 46 | 3 | 5 | -1.407 | 98158 | 1258602 |
| Extrapolated | 46 | 3 | 5 | -1.376 | 96204 | 1248909 |

Effort is mean per-wheel squared raw command summed over a 100 ms held slot or the entire 80-tick outcome interval. Matched crossing does not mean matched actions. Mean absolute wheel difference vs ideal was 57.06 one, 19.95 repeated, 12.63 extrapolated. Both multistep methods gained in three starts and lost in four vs ordinary. Delivered at 40 ms was the narrow successful stratum (12 to 15). Delivered at 100 ms held 12. Dropped first command gave 11 at 40 ms and 8 at 100 ms, vs 12 ordinary in each. Delivery is not available to the policy.

Local timing diagnostic. The simulated deadline was enforced by trajectory timestamps, not actual execution speed. Allocating a new shelf inside the decision exceeded the 5 or 10 ms compute window for 38 single, 45 repeated and 37 extrapolated calls out of 64. Preallocating an empty instance ahead of packets preserved every output. Local Node 95th percentile processing times then measured .290, 1.024 and 1.088 ms respectively, with 1, 0 and 0 misses. No measured device or communication guarantee. These measurements do not retroactively model late fallback in the simulation.

Run node volumes/bolt_pascal/settle.cjs NEW.json and node volumes/bolt_pascal/check_settle.cjs NEW_REPORT.json. The latter rebuilds every sensor choice from results/settle.json alone plus frozen shelf weights. Run node volumes/bolt_pascal/preallocated.cjs NEW_TIMING.json to repeat the timing challenge. Saved reports are results/settle_check.json and results/preallocated.json.

Next decision. Before changing the pilot, isolate the narrow delivered 40 ms effect. Compare uninterrupted steering, a single brake hold then immediate steering, and a second held command under command loss where the transport preserves normal steering instead of applying zero. Do not select by hidden delivery. Check whether ordinary losses depend on zero-command masking rather than the steering readout.
