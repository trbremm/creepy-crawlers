# Which arm started the ripple?

> Connect this to the information river research.

Before measuring at 9e2350c2. Read the local 1146 river and 1151 tributary experiments (seam-return checkout at b1bcab35 with work in progress) and [the receiver study](https://github.com/trbremm/creepy-crawlers/commit/334b2335). The original river reinforces outgoing visits. Capture of a shared route does not establish that the receiver can tell the tributaries apart. Lookup returned L20 and L233. Check what is available before the join, probe after it on fresh backgrounds and keep the observer outside the animal. This tests that question in the existing brain, without adding a packet router.

Two identical tip events on arm 5 or 7 flank lobe 6. The symmetric lateral term merges equal messages. But the forecast tissue retains separate left and right changes. Supply balanced histories in which one tip precedes contact on arm 6 by one tick, then exchange the two sources. I expect the forecast to distinguish them after learning, even when the ordinary lateral input is held equal. Replacing just the two local learned weights should reverse that distinction. I expect glands to speed acquisition versus the fixed learner. If an equal rate does as well, do not credit glands with creating the path. Compare the same probes on identical novel swim backgrounds, also measure arm commands and test whether the trace survives changed contingencies.


Follow-up prediction after inspecting the count cross. At the river study's selected seed 126 position 0, route crossing itself to a simulated tip bit and absence to the other tip at known times. Start on balanced material, then change to the reversed counts without changing the mapping. I expect a frozen receiver to retain excessive confidence at the late site. Continuing to learn should lower held-out squared error there by moving the frequent cue toward .5. The early read should keep the distinction. This interface is a bench intervention, never a controller.


The three adapted late reads stayed below .30 for the frequent crossing, missing the approximate .5 target. Test the same orderings at fixed learning rate. If the fast field overreacts to surprising errors the fixed learner may be better calibrated.


Before a final test. [Clockless](https://github.com/trbremm/creepy-crawlers/commit/0713c527) warns that absence is not available when the reader does not know the trial boundary. Use only the two learned coefficients from layout zero, frozen in an otherwise naive receiver. Test every tick on three fresh backgrounds with random cues separated by 3 to 12 ticks. A threshold of .5 is an offline observer only. Expect the source-specific forecasts to retain events, pooled weights to miss them, and negative responses to the falling edge to cost squared error.

## Where the address survives

[Results](../../kraken/results/river.json) and [summary](../../kraken/results/river-summary.json). Six seed 11 swim recordings, food rotations 0, .117, -.331, .508, -.229 and .731 radians. Replay the senses, replacing just the tip bits of arms 5, 6 and 7. Each 16-tick round includes one touch per neighbour, eight ticks apart, alternating order across rounds. One predicts arm 6 contact 20 ms later, the other does not. After 12 rounds exchange the contingency for 12 more. Both assignments per recording. No teacher action, reward or score enters the animal. This is a supplied contact pattern, not evidence that the ocean generates such cues.

For cell 7 in lobe 6, after 12 rounds the mean difference between the two learned prediction coefficients was .797 with glands, .731 at the original rate, .777 at a constant matched per-lobe mean and .799 with a circular 32-tick shift. After one round the gland vs original difference was .227 vs .078. Reversing the cue flipped the sign in round five on all 12 gland histories, also five at fixed rate and four at the matched constant. No learning held the difference at zero. Pairing by temporal slot instead of source made the mean signed contrast zero across opposite assignments. This is not a test of random cues by itself. The glands modulate acquisition. They are unnecessary for distinguishing sides here.

Transplant only the two neighbouring coefficients at round 12 to 17 later starts per assignment with the three diagnostic touch channels quiet. Freeze writes. Present one tip then no contact to expose the next motor request. With the ordinary outgoing histories intact the lateral sum sometimes differs slightly. Replacing both senders' outgoing rows at the second step with their no-cue rows forces the same lateral input. The ordered traces have already seen which cue occurred. Mean squared forecast error .0212 and mean absolute arm 6 terminal torque request difference .0187. Pooling the two coefficients preserves their sum, erases that command difference and gives .2606 error. Swapping them reverses every paired difference and gives .8185. These 204 pairs reuse 12 learned histories. This is a request under fixed senses, not a measured improvement in physical action.

## Crossing the river data with the receiver

The [count file](../../kraken/results/river-counts.json) is copied verbatim from library/methods/river_probes.json at 334b2335. Classify source by crossing or absence. Set polarity and choose an observation site only on fit counts. Test on held-out counts. Cross both orientations equally with the Kraken probes so address accuracy p yields expected error p times correct loss plus (1-p) times swapped loss. This calculation assumes independent copies and known boundaries. It does not run packet physics inside the swimmer.

| Histories | Early error | Late error | Site chosen on fit |
|---|---:|---:|---:|
| All 82 | .0414 | .1258 | .0273 |
| 21 with B majority at late edge on fit | .0412 | .4152 | .0412 |
| Other 61 | .0414 | .0261 | .0225 |

[Receiver replay](../../kraken/results/river-switch.json). Seed 126 position 0. Generate 512 events from the exact per-source fit counts shuffled with three orders, separated by eight ticks. Passage stimulates arm 5, absence arm 7. Source A alone supplies next-tick contact on arm 6. Other senses cycle through 500 baseline ticks. Train on balanced counts then train on reversed-history counts. Evaluate both checkpoints against test counts using verified frozen quiet-cue outputs. In the late test edge A crosses 247 times out of 256 in both histories, B goes from 0 to 255. Error .0174 before, .5087 with old learning after the change, .3130 after further experience. The constant .5 guess scores .25. Fixed-rate adaptation also misses (.3104). Early stays below .0001. These are new shuffled events built from counts, not original packet order.

## Without a supplied trial clock

[All-tick results](../../kraken/results/river-clock.json). Separate transfer test on distinct tip cues, not the merged river. Across three new layouts and both source assignments, the threshold observer correctly anticipated 202/202 contacts with zero false alarms across 2798 quiet ticks. Fixed learning did too. Pooling missed all 202 and generated 202 false alarms. The falling edge prediction was too high after pooling because the previous receiver touch was still the baseline. Squared errors summed to 17.32 for glands and 29.33 at fixed rate. This test transfers only two weights from the first layout into fresh tissue. The same 20 ms lag and isolated cues are supplied. It does not establish a general clockless decoder or address recovery after irreversible loss. Next compare the information a third arm adds about the same cue in a live, unfamiliar contact sequence.

## Replay

From the repository root with Node 22 and Python 3.13 run in order

~~~sh
node kraken/river.mjs
node kraken/river-switch.mjs
node kraken/river-clock.mjs
python kraken/river_report.py
~~~

Serve docs over HTTP and open /kraken/phase.html#river. [Phone chart](../../kraken/results/river.png). The live swimmer, genome and glands remain unchanged.
