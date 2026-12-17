# Can Cajal find the informative Kraken probe?

> Could we use/improve cajal for this?

Prediction before running at 0c6dccc8. Lookup on cajal river points to L231. The branch has the reciprocal voice instrument. Reuse the actual [adaptive Cajal](https://github.com/trbremm/creepy-crawlers/commit/3274e831) with its trained checkpoints from e8179afe. The [calibration study](https://github.com/trbremm/creepy-crawlers/commit/e8179afe) warns that choosing where to look and reading the result are separate jobs. No changes to the swimmer, no training feedback to Kraken.

Using the [river assay](1224-kraken-river.md), ask which neighbour predicted arm 6 contact. Supply one paired measurement of either the ordinary lateral input or the terminal command request. Keep physical order 5 minus 7 regardless of the correct label. I predict Cajal will learn to follow the latter after the cables exchange, beating frozen and deaf copies in ungraded trials. A fixed torque wire should match or beat him if the observer knows where it is. Test the original signed voltage scale and twice that gain. Pooling two learned inputs and equalizing the parallel route should reduce all source answers to chance. Check separate unseen histories and test both directions without feeding the answer into the instrument.

First run. 121/288 adaptive, 150 deaf, 112 double gain. First motor readings are about +/- .019. Before using the remaining windows, predict that matching a unit input by multiplying by 50 and testing both polarities will separate interpretation from selection. Pick polarity by adaptive score on the first schedule, then repeat both on untouched time windows with opposite initial socket and a new shuffle. Same histories and layouts. Look for failure after pooling.

Selected positive voltage (+50 times arm 5 minus arm 7) after 284/288 vs 116/288 negative. My first wiring was backwards for these checkpoints. Compare positive unit gain, locked, pooled, clamped and reversed coefficients at the selected gain. Predict the positive high gain survives clamping and loses its advantage with pooled coefficients. For a causal swap, keep lessons intact and exchange the weights only on blind clamped trials.

## The two probes

This extends Cajal's instrument bench. The Mendel developer and wave runtime are byte copies from e8179afe. The three compact checkpoints contain exact fields from cajal/reversal/{11,29,47}.json there. Pandora rebuilds each board and checks its digest. The Node runner uses the local voice tissue offline. Cajal v2 chooses a socket on one pulse, then reports on another. Only the bench knows the map and answer. Correct and incorrect lessons return +1 and -1 after the report. Blind trials return zero. A restart after 143 trials must reproduce every raw row and the final state on the original setting.

[Generate the taps](../../cajal/kraken.mjs) from seed 11, six fresh food rotations. Replay recorded swim senses with the three terminal contacts cleared. For each of 64 times starting at tick 200 transplant only the two forecast coefficients from round 12 of each matching training history into frozen copies. Compare touching arm 5 against touching arm 7 on the same background. One Cajal reading costs two counterfactual runs. Socket alternatives are the immediate summed lateral message into cell 7 of lobe 6 and the next terminal torque request from arm 6. The bench records the forecast for auditing. It never gives that third value to Cajal.

[Run the comparison](../../pandora/cajal_river.py). Each pupil faces six blocks with alternating wiring. Each block contains 48 shuffled lessons then 16 shuffled ungraded trials balanced by source. Panel offsets 0-23 and 48-55 on the first schedule, 24-47 and 56-63 on the second. The second swaps the initial cable map and shuffles independently. Held times share histories, specimens and nearby frames. They are correlated. No claim of independent ocean trials.

In [the scores](../../cajal/river-results.json), gain is the multiplier **before** the reader's initial minus sign. Thus flipped is +50. Motor counts ungraded torque probes and first16 counts torque choices in the first 16 graded trials per block. Locked freezes probe learning only. Forced motor supplies the correct instrument externally.

~~~sh
node cajal/kraken.mjs > cajal/river-taps.json
python -m pandora.cajal_river > cajal/river-results.json
python -m unittest cajal.test_probe cajal.test_river
~~~

## He followed the transplanted memory

Correct out of 288 ungraded readings per schedule.

| Instrument | First | Second |
|---|---:|---:|
| Initial negative polarity |121|116|
| Negative at 50x |116|99|
| Positive at 1x |279|273|
| Positive at 50x |284|280|
| Positive at 50x, locked probe preferences |219|216|
| Positive at 50x, supplied torque socket |287|287|
| Deaf |150|144|
| Positive at 50x, equal lateral inputs |284|281|
| Same, pool weights at test |151|145|
| Same, swap weights at test |3|5|

On the second schedule the three pupils scored 94, 92 and 94 out of 96. They picked torque 178/288 times early in lessons and 277/288 in blind trials. The locked copy chose torque 140 times in blind trials. Changing polarity accounts for most of the rescue. Gain adds seven correct on the second schedule. A known torque socket still wins.

In the last three rows both neighbours send the no-touch histories before the next tick. Lessons stay identical across those rows. During testing the cables and source labels stay put. Changing only the two forecast weights flips what the instrument reports about the original training history. This identifies a readable local memory under intervention. A supplied polarity, paired touches, one fixed swimmer seed and graded lessons limit the claim. No new animal behaviour or independent discovery of a probe in a continuous swim. Next question — can Cajal find the address from a single naturally occurring touch when there is no matched twin?
