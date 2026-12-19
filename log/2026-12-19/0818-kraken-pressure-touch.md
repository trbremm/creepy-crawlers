# Can a tip remember a touch between clock ticks?

Prediction before running. Reuse L231, the Historian [swap witness](../2026-12-17/2157-swap-witness.md), the [two-clock trial](0641-kraken-pressure-mechanics.md), the Mendel v15 host and the existing signed pressure step. Pandora's disk pressure supplier is unrelated. Extend the experimental genome interpreter through Pandora. No tag for food, tip number, correct time or motor target goes into the receptor.

At each segment charge a local pressure reservoir from contact through an inlet inhibited by the previous 2 ms contact pressure. Drain on the 20 ms sensory clock. Leave the direct touch level intact. A held touch remains a level. Count distinct onsets separately from levels. Predict a plain leaky reservoir will echo contacts already seen at the boundary, whereas local inhibition will restore all single missed contacts and never add a sample to any already sampled single contact. Sweep all ten phases and durations 1 to 30 solver steps. Check silence, sustained contact, two taps and address isolation. Expect two separate touches in a single sensory interval to be ambiguous on a binary line.

Replay the three archived placements and unseen offsets with the same one-tick motor intervention. Compare v15, cut, ungated, intact and swapped addresses. Predict the 102 ms onset reaches the actual tip input at 120 ms and reproduces the archived motor change without an external correction. Expect the 100 ms onset to reach it just once. Restart with pressure pending. Assess later recontact separately. This is a supplied transducer, not a learned rule.

## Before unforced swimming

The study recovered 2 of 2 missed placements without altering the seven already sensed. Ungated pressure stretched six. The 300 single-touch sweeps passed. The two-tap check counted gaps between output highs and reported no separated responses. Its original design gave the first tap only tick one and the second only tick one or two. Split collapsed samples from adjacent samples, and extend spacing beyond two intervals before interpreting that negative.

Now remove the entire imposed command and let each of the three archived postures control its own arms with the pressure-to-eye path active. Keep the same pair and positive pressure history. Offer two targets at onset 114 with unsigned angles 1.08, 1.14 and 1.20 radians and the previous radial clearance. Record all 64 receptor contact lines, including any non-target contacts, in each run. Pair v15 and v16 from the same start. Predict at least one sub-tick recovery in the nine intact swims. Score each run against its own 2 ms tape, preserving sustained levels. Count collisions on the binary line, direct samples and added samples separately. Check that the first motor divergence follows an added sensory sample. Do not equate any divergence with a benefit.

## Before decoding the collision

In nine intact swims the 42 segment episodes included three that missed direct sampling. Two added a sample and changed motor output immediately. Segment 47 in B at 1.20 radians also had three solver hits starting at 2204 then a new one at 2210, a sampling boundary. One binary high covered both. Does pressure still tell them apart?

Predict that before draining, the reservoir plus the direct inlet attenuated by the preceding contact pressure separates zero, one and two onsets in a ten-step interval. The earliest unit pulse retains 0.95^8 or more, and two contribute over 1.32. Use fixed thresholds 0.5 and 1.25. Count three or more as overflow in the independent score. Evaluate all 2048 binary histories of the preceding boundary followed by ten steps, including held contacts and re-taps. Check the collision in the live run before draining. This is a Cajal measurement only. No count is sent to the swimmer.

## Results

[Phone comparison](../../kraken/results/skin-v1/touch.png). A touch already sampled at 100 ms stayed at 100 alone. A touch that began at 102 and ended before 120 reached the same segment at 120 alone. The delivered bit reproduced the external correction's next ten control vectors including the immediate -0.0235525 change at joint 7. Swapping the memory readout within adjacent segment pairs reproduced the inward correction instead. No later sampled recontact in the missed case. At nine placements, two misses recovered and seven detected contacts remained unchanged. The open inlet added a spurious sample in six of those seven. The cut matched the original. Branches start from the archived B posture at target onset 112, angle 1.14 plus the recorded offsets. Only this panel replays the fixed 100 ms command.

| Single contacts | Exact sensory tape | Missed | Extended |
|---|---:|---:|---:|
| Direct only | 255 | 45 | 0 |
| Open inlet | 75 | 0 | 225 |
| Inhibited inlet | 300 | 0 | 0 |

An extended high is an extra level sample, not proof the brain consciously counted two events. Long holds keep their normal high samples. The earlier 126 double-tap stress cases were too close to show an intervening low. With the second tap allowed through step 40, 36 of 306 pairs collapsed into one high, 90 were adjacent highs and 180 had a separating low.

Cajal read the reservoir together with the local instantaneous onset before projection to the touch bit. In all 2048 histories, the 12 no-onset patterns stayed below 0.000002, 220 single onsets were between 0.6634 and 1.00001 and all 1816 higher counts exceeded 1.398. The live collision measured 0.773781 retained plus 1 incoming. The code distinguished two or more from one at every audited free-swim boundary. It cannot count exactly above two. The binary input still merged the collision. No external count entered the brain.

The unforced simulations used the three archived omission starts with the same positive pressure history, fixed target offers and existing locked learning controls. Commands came from the live controller. In A at angle 1.08 and B at 1.20 a five-step and a one-step contact reached segment 47 at ticks 149 and 222 respectively. Each coincided with the first motor divergence. Seven other pairs had no divergence. These were rare events in small deterministic trials, with no evidence of improved feeding or learned timing.

## Mechanism and replay

Pandora derives the [v16 genome](../../kraken/results/skin-v1/genome.json) from v15. Mendel supplies two local pressure sites per segment. The simulator supplies binary contact at 2 ms, not contact force. The fast site holds the previous level. Inhibition by that pressure reduces the inlet for ongoing contact. The slow site retains 95 percent per step. The clock reads the maximum of direct touch and the thresholded trace at 0.5, drains the reservoir and skips charging at that already sampled instant. The pressure operation is reused. The inlet, inhibition, read clock and drain are engineered. No behavior, timing policy or new weights were learned. The original host remains available. No change to the default genome.

Run `python -m pandora.kraken_skin FRESH_DIRECTORY` from the repository root. Compare the genome and [A](../../kraken/results/skin-v1/skin0.json), [B](../../kraken/results/skin-v1/skin1.json), [C](../../kraken/results/skin-v1/skin2.json) outputs byte for byte. Each file also contains one third of the B placement panel. Each of nine snapshots immediately before the 120 ms read reproduced the next ten sensory samples at the tip and all 128 commands per tick in a new disconnected process. A separate fresh growth reproduced all four files byte for byte. Render the checked-in panel with `python cajal/grove_skin_plot.py` using Pillow and Segoe UI. Independent verification remains open.

Next ask whether the live pressure field can use the amount left in the trace to distinguish a re-tap from a single touch without an external count.
