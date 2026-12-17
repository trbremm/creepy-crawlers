# Curiosity and two familiar signals

> Let's do both! Give him a curiosity gland and see if Cajal can learn to notice changes in the relationships between signals 🕺

Prediction at 3da34945. Lookup curiosity coincidence returned L227. Separate practice from evaluation. Reuse the [satisfaction controls](1425-kraken-satisfaction.md) and Cajal's wave and reward contacts. Treat local curiosity as a rise in prediction advantage over holding the last sensation. I expect boosting sensory sensitivity where that advantage improves to produce more distinct late postures than the parent and a time-constant matched gain. Check displacement independently. Cajal's prior probes missed changes below threshold. Test a new paired receptor with independently wired polarities. Predict it can learn to distinguish original timing from a half-beat shift on unseen swims, beating frozen and single-channel readers. Use arm 5 cells 9 and 11 from the [earlier observation](1244-cajal-swim.md). Keep both signal distributions exactly equal across classes. This pair and delay are supplied. No instructions go to the swimmer.

First outcome and follow-up. The original 12-step shift from the jet-era rhythm was nearly an identity operation in these arm-only recordings. Mean absolute change of cell 11 on training windows .02446 compared with 1.45733 for a six-tick shift. Paired score 836/1728. Before new recordings, test a six-tick shift on this same pair and on cell 11 paired with another lobe. Select the most positively correlated other cell 11 on practice records only, keep that choice for all new swims. Predict better separation for that pair. Use three previously unused food rotations and test label reversal and each single channel. This follow-up explicitly supplies a pair chosen for its relationship. No independent probe discovery claim.

## A local curiosity gland

[Pandora intake](../../pandora/kraken_curiosity.py) and [Mendel extension](../../mendel/kraken_curiosity.cjs) reuse the satisfaction swimmer. Each of eight lobes compares its forecast to repeating the previous sample. For each of its 32 receptors subtract absolute forecast error from absolute hold error and divide by their sum plus .01. Smooth the mean at .12 and .012 per tick. The gland level is tanh of eight times the positive fast-minus-slow difference. The previous level raises the existing sensory error gain by up to 45% of the remaining gap to one. This definition can respond to a recovery from poor performance too. It supplies no motion rule or preferred direction.

[Live results](../../kraken/results/curiosity-v1/results.json) over nine food rotations, seed 11, arms only, 16 seconds. Parent measurements matched the previous study exactly. The bypass reproduced the parent at zero rotation. A matched comparison holds each arm at its own mean level from the paired live swim, requiring future information. No input from Cajal. The simulation blocks network calls and restores the last 40 updates exactly.

| Condition | Net cm | Last eight seconds cm | Later posture difference rad |
|---|---:|---:|---:|
| Parent with satisfaction | 14.13 | .75 | .02052 |
| Curiosity | 11.96 | .68 | .01813 |
| Constant matched by lobe | 16.23 | 1.20 | .01774 |

Using the same nearest early posture measure across 64 hinges as before, novelty rose in three of nine vs parent, six vs matched constant. Total displacement rose in only two vs parent. My prediction failed. This gain change alone has not demonstrated greater exploration. The new toy defaults to Curiosity gland. Disconnect it to leave base curiosity alone or choose Reward with satisfaction to replay the parent.

## What Cajal learned

[Paired assay](../../cajal/relations.mjs). A validated Cajal v5 board extends the v2 lattice with a new sensory face. Four rows receive the four signed sums of the two voltages plus tonic drive. A fifth receives drive alone. The field and existing nonlinear contacts process them. No correlation, time offset, arm ID or class enters the pupil. The first pulse's socket choice is unused and frozen. The second pulse's plastic contacts learn to report shifted or original through +1 or -1 feedback. Label reversal trains against opposite answers and is scored on the ordinary labels. Frozen starts untrained. The shuffled control receives permuted labels. Each one-channel pupil trains and tests with one input removed.

Each example is a single pair of readings. The experimenter creates an alternative by circularly shifting one channel within 24 updates. Both classes contain exactly the same samples in each channel. Readers 11, 29 and 47 each saw 576 shuffled lessons from six layouts at ticks 250 through 273 (zero based), then 576 ungraded reports on three held layouts at offsets 510 and 710. Both parent and curious recordings are used. Training angles 0, .37, -.61, .19, -.48 and .82. First test angles .296, -.745 and .533. Follow-ups use .113, -.312 and .694. Restart at the practice boundary reproduced every paired report. The 1728 decisions reuse correlated windows across readers. They are not independent swims.

| Pair and shift | Paired | First alone | Second alone | Frozen | Shuffled | Reversed |
|---|---:|---:|---:|---:|---:|---:|
| [Arm 5 cells 9 and 11, 240 ms](../../kraken/results/curiosity-v1/cajal.json) | 836 | 838 | 840 | 870 | 857 | 841 |
| [Same pair, 120 ms](../../kraken/results/curiosity-v1/cajal-short.json) | 844 | 834 | 868 | 871 | 853 | 856 |
| [Arms 8 and 5 cell 11, 120 ms](../../kraken/results/curiosity-v1/cajal-cross.json) | 1384 | 855 | 868 | 866 | 945 | 324 |

[Selection](../../kraken/results/curiosity-v1/selection.json) used the highest mean Pearson correlation with arm 5 cell 11 among the seven other copies of cell 11 in the practice windows (.910 for arm 8). The three paired readers got 453, 469 and 462 of 576. That supports learned sensitivity to a supplied relationship. It does not show independent selection, a temporal model, causality or detection of spontaneous changes. A reader can answer from simultaneous values alone.

[Phone chart](../../kraken/results/curiosity-v1/lag.png) and /kraken/phase.html#lag sweep the first held curiosity window at .113 radians. The chart restores the three learned report banks and averages the actual field probabilities over 24 samples per shift. The 96% at 120 ms is a response on this one window. Held accuracy across all windows was 80.1%.

## Replay

Python 3.13 and Node 22 from root. Use a fresh folder and compare parsed JSON to kraken/results/curiosity-v1. The last two commands read the committed data. The chart command refreshes docs/kraken/lag-data.js.

~~~sh
python -m pandora.kraken_curiosity out/fresh-curiosity
python kraken/curiosity_report.py
python -c "from pandora.kraken_curiosity import chart; chart()"
~~~
