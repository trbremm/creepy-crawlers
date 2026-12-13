## 2026-12-13 06:08 — BOLT direction gate trades false brakes for real turns

Parent audit at 20 ms confirmed clean five of 155 phase-repeated opportunities, 16/120 disturbed single false requests, 64 of 143 early requests including 16 of 26 gains, and two losses. Early gains do not show repeat recognition.

Challenge. Does direction consistency reject only the chosen geometry? Verdict. Yes. Aligning direction preserved the five clean rescues, yet accepted every eligible parallel impostor and rejected all eligible genuine perpendicular and reversed second taps. Do not treat agreement in direction as a general repeat detector.

Reused all 24 prior fixtures across five host phases per condition. Frozen raw body edge and late memory, 8 mm progress gate, 100 ms hold, dispatch at 20, 40 and 80 ms. Added cosine >= .5 with preceding detected edge, either directly on body-frame differences or after rotating each sampled acceleration into a common frame before differencing. Only the latter adds a synthetic heading quantized to one degree. Ground-truth direction enters the world generator and scoring only. The reader accesses acceleration, rounded x progress and optionally heading on the actual 100 ms sample stream. Privileged pilot steering and ordinary local fallback continue outside the override.

| Condition per 120 phase histories | Unfiltered requests | Raw direction | Aligned direction |
| --- | ---: | ---: | ---: |
| Clean same direction gap 40 | 16 | 8 | 16 |
| Clean same direction gap 45 | 16 | 8 | 16 |
| Clean same direction gap 48 | 0 | 0 | 0 |
| Genuine 90 degree turn gap 45 | 16 | 4 | 0 |
| Genuine 180 degree turn gap 45 | 16 | 0 | 0 |
| Clean single | 0 | 0 | 0 |
| Single plus parallel disturbance | 16 | 8 | 16 |
| Single plus perpendicular disturbance | 16 | 4 | 0 |
| Single plus opposite disturbance | 16 | 0 | 0 |

At 20 and 40 ms, same-direction clean saves were 5 unfiltered, 3 raw, 5 aligned. None at 80 ms. Rotation between samples reached 84 degrees. A constant quarter-turn change to the heading reference preserved every aligned cosine within 1e-10. Genuine turned cases lost every eligible aligned admission, though no strict endpoint signs changed there. For these cases the final projection uses the actual second direction and is not equivalent to recognition accuracy. No strict endpoint regressions occurred in the tested subset. The prior two losses were in other gaps.

Disturbances were two opposite .075 g samples at 145 and 150 in a chosen world direction relative to the first knock. Adding a real second knock at 153 to each disturbed single yielded the same early request counts as the last three rows. Every sampled prefix before tick 153 was identical to its corresponding single case, including every early choice. All 16 aligned parallel requests were early. Their apparent gains were 4/4/3 for 20/40/80 ms, which cannot show the reader saw the later tap. Rejected perpendicular and opposite disturbances each had the same unfiltered early gains.

Missing vs discarded information. Under matched single-world wheel histories, for each clean gap, 48/120 phase histories were exactly identical by the first sampling deadline, 48 captured a subthreshold tail and 24 captured the peak. At gap 48 even peak capture did not also capture the first peak on that phase. No direction gate recovers missing timing. In contrast the eligible turned cases had measured cues that were discarded.

Exploratory confound. At gap 45 the sampled raw edge norms of eligible true taps spanned .223 to .247 g across directions, versus .137 to .161 g for the competing two-sample disturbances. This is a distinction in these stimuli, not a validated threshold. A more demanding comparison must overlap amplitudes and include weak true knocks.

Run node volumes/bolt_pascal/direction.cjs NEW.json and node volumes/bolt_pascal/check_direction.cjs NEW_REPORT.json. The latter reads preserved results/direction.json and checks matched disturbed histories, action signs, timing and fresh causal prefixes. The simulation also checks the previous clean endpoints, matched motion comparisons and frame invariance. Results in results/direction_check.json. Synthetic accelerometer and heading only. No physical commands.

Next question. Can the available packet values separate parallel impostors from genuine events when edge amplitudes overlap? Compare pulse shape, pre-event baseline and single-sample magnitude with all choices frozen. Explicitly include a matched waveform that cannot be distinguished until a later sample, and keep false single actions separate from apparent paired gains.
