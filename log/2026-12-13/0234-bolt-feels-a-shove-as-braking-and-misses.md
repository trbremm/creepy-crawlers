## 2026-12-13 02:34 — BOLT feels a shove as braking and misses delayed rebounds

Parent audit verified the half-strength series 19/24/25 after drops and 30/30/30 after delivery with 0/1/5 wrong ticks. It also confirmed 96 identical host histories and 192/240 late cues with four isolated spike errors. Both results are conditional on the simulated sockets.

Challenge 1. Does opposite-tail confirmation identify knocks or the exact shape used by this simulator? Verdict. Strong shape dependence. The bit is unsuitable as a general knock cue.

Held out 96 first-tap moving histories with fresh angles, seeds, nominal and slick floors, gaps 45 and 49. Replay a synthetic second pulse in the body acceleration stream. Vary sign, 0 or 60 degree rebound rotation, .17 to .30 g peak, add uniform noise up to .006 g per component, and keep matched noise across shapes. This grid pairs strength with rotation instead of fully crossing them, so only compare shapes on identical rows. Deadline remains the first host sample at or after onset. Prefix checks ensure no future access. The following are phase replays, not independent animals.

Out of 480 per shape, frozen fast onset plus original memory caught all 480 nonquiet inputs of every shape. The frozen opposite-tail rule admitted 376 prompt rebounds at -.35 times peak, 28 weak at -.05, 8 delayed by one extra update and zero same-sign. It also admitted 8 isolated spikes and 268 deliberately biphasic non-knock disturbances (-.20). Neither reader admitted silence. Four phases have time to see a confirming sample, so 384 was the maximum. Fast onboard capture remains hypothetical.

Challenge 2. Can the signed acceleration reader from 0232 separate motor response from a competing shove? Verdict. Its delivery label degrades markedly. Its action choice still avoids some harmful repeats and misses some useful ones. These are separate tests.

Replayed all 41 eligible starts and both channel outcomes of observable_exam, verifying exact baseline readings and endpoints. After a drop, move the body and rim along the x sign of the initial brake request. After delivery, push against that sign. Add .035 g times .02 s times 9.81 to velocity each affected update. Perturb only the last update before the +100 ms decision, then independently test all five. The terminal perturbation changes acceleration while preserving rounded locator progress exactly because the impulse follows the position update. These deliberately opposing challenges depend on channel labels in the world generator. No labels reach the readout. Both action continuations see identical acceleration and locator packets through choice. The reader sees requested sign times body-forward acceleration only, threshold .02214105627 g from the earlier work. The subsequent direction still uses rounded locator progress. The pilot provides its 20 ms trigger and steering. No verified hardware alignment.

Delivery classifications were 77/82 unchanged, 51/82 terminal push, 53/82 sustained. Among 20 pairs with equal measured progress across delivery outcomes, the unperturbed reader got 38/40 and terminal push 32/40. Only five pairs matched after sustained push and the reader got 5/10 there. Do not interpret these constructed mixtures as fault rates.

Origin returns at +80 in order of no retry, selected retry, always half, out of 41 each.

| World | Drop | Delivered with receipt missing | Wrong-way ticks selected / always, delivered |
| --- | --- | --- | --- |
| Original | 28 / 34 / 34 | 40 / 40 / 40 | 0 / 3 |
| Terminal | 31 / 35 / 36 | 38 / 38 / 38 | 0 / 2 |
| Sustained | 38 / 40 / 41 | 32 / 32 / 31 | 0 / 0 |

No selected decision lost an old return versus zero. One dropped-command rescue was missed in each shove condition. World 110566 terminal, both channel histories report 13 mm of latest progress. The drop read .022187 g, just over cutoff, so no retry and +10.02 mm endpoint. Half would have yielded -1.07 mm. World 110562 sustained missed +2.82 to -9.26 mm. World 110565 sustained delivery correctly withheld a harmful repeat (-.57 to +2.98 mm). This last loss occurred despite no wrong-way ticks in the retry slot. Motor direction alone is insufficient to assess success.

Run node volumes/bolt_pascal/shape.cjs NEW_SHAPE.json and node volumes/bolt_pascal/shove.cjs NEW_SHOVE.json then node volumes/bolt_pascal/check_shove.cjs NEW_REPORT.json. The checker reads results/shove.json. Preserved results/shape.json and results/shove_check.json. No hardware or publication.

Next question. At the same 100 ms deadline, can signed progress and recent change in progress predict whether a repeat helps across shoves of either sign, varied independently of channel? Include a no-action cost and a check on original endpoint losses. Keep the 20 ms cue and the upstream waveform limitation separate.
