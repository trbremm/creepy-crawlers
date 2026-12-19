# Does the same command work at a different moment?

Prediction before running. The [adhesion test](0621-kraken-pressure-balance.md) traced third-tick release to one tip in B. The [earlier windows](0521-kraken-pressure-windows.md) usually failed. Reuse the Historian [swap witness](../2026-12-17/2157-swap-witness.md) and L231. The matched Pandora disk-pressure case has no motor supplier. Keep the same host, positive history, angle and onsets 112, 114, 116. Vary only the one permitted visual tick relative to first contact. The motor intervention runs outside the live loop as a diagnostic.

Predict the tip adhesion request already drops to zero on at least two of the three ineffective first ticks. To separate motor recruitment from mechanical opportunity, take each onset's entire set of 128 commands from the previous third-tick experiment. Replay the very same vector at each of ticks 1, 2 and 3 with the eye coupling disconnected. Also replay its disconnected counterpart. Verify full applied controls including power scaling. Predict no immediate separation at tick one and three immediate separations at tick three from the exposed vector. The disconnected vector should retain all nine. Score contact on the intervention tick separately from later loss. A difference at the same applied control locates a dependency on physical state. A later difference can also involve feedback.

## Before observing every physics step

Both early predictions failed. Native first-tick tip adhesion stayed positive at all three onsets. The fixed exposed command interrupted contact on the first tick in two cases. At onset 112, that same vector broke contact on tick 1, failed on tick 2, and broke contact on tick 3. Native tick 2 there produced zero tip adhesion yet still held for 47 sampled ticks. The disconnected vector never interrupted contact immediately.

Do the 20 ms samples hide brief contact losses? Record the contact list used by each 2 ms solver step without advancing or recomputing dynamics. Compare every tenth reading to the original sample, including the complete off and pulse tapes. Predict at least one hidden interruption in the long zero-tip cases at 112 age 2 and 116 age 1. Reject the hidden interruption explanation if contact persists through every solver sample. Test fixed tip and full pulse separately. Do not equate time spent in the contact list with force.

## Prediction on untested placements

The hidden interruption prediction failed. At onset 112, age two, the zero-tip vector held through 462 physics steps from the initial sampled touch. The same vector permitted only 8 and 30 steps at ages one and three. The native positive pulse left a small nonzero request at age one. This is a narrow causal fork. Does it survive a new placement?

Freeze the two archived commands at onset 112. Compare the disconnected vector with that same vector after setting only tip adhesion to zero at each age. Shift both target angles symmetrically by changing the unsigned angle from 1.14 by +/-0.0001, +/-0.001, +/-0.005 and +/-0.01 radians. No reselection. A qualifying window needs the original tip alone touching through ages zero to two before the respective interventions, followed by immediate breaks for ages one and three and no break through 25 sampled ticks at age two. Require all three nonzero controls to retain contact for 25 samples. Predict at least one of the two smallest shifts qualifies and fewer than half of all eight qualify. Keep misses.

## Prediction about the sampling boundary

Only -0.0001 qualified. For +0.0001 the first sampled touch moved from offset 4 to 5. The first two outcomes changed from short then long to long then short. The absolute command times overlap across the two placements. Before interpreting this as a sharp mechanical sensitivity, locate the actual first solver contact on each approach. Predict that the two first solver contacts differ by at most two steps despite a whole controller tick of apparent delay. Replay the zero-tip vector at **fixed times** 100, 120 and 140 ms after target placement for both angles and the original. Compare first loss within 80 ms of command onset. I expect at least one pair of placements to agree across the shared times despite disagreement on contact-relative timing. No coupling to the eye in this comparison.

## Before checking the sensory input

At +0.0001 and fixed time 100 ms the controller-rate tape missed the entire contact. The solver saw nine contacts from 102 through 118 ms inclusive. Predict the actual tip touch input is low at both 100 and 120 ms while all nine solves involve that tip. At -0.0001 expect nine solves starting at 100 and a high tip touch input at 100 ms. Measure directly. Other sensors could signal the interaction later.

## Before replaying the missed sensory bit

Both sensory predictions passed. Would the missed bit affect motor output? Keep the three placements and fixed 100 ms command, with exposure disconnected. At the 120 ms sample, pulse the actual tip touch input only if the previous ten solves contained tip contact missed by both endpoint samples. Compare unchanged, next segment inward (same arm, segment 6), and true tip. Predict the tip intervention changes at least one command by over 1e-9 in the first 10 ticks on the missed placement, with a different vector than the adjacent intervention. Require the two already detected placements to be identical. Measure later recontact separately. This is a one-sample external replay, not an installed sensor or a claim that the creature benefits.

## What went missing

[Two clocks on a phone](../../kraken/results/wave-v1/clock.png) and [the mechanical replay](../../kraken/results/wave-v1/mechanics.png). An entire tip contact disappeared between sensory samples. The 2 ms solver list and the 20 ms sensory readout agreed at every checked common boundary. The discrepancy was in the intervening time. This is a simulated contact flag, with duration counted in solver intervals. No measurement of continuous force.

| Target angle | First solver contact | First sampled contact without intervention | First loss for command at 100 ms | At 120 ms | At 140 ms |
|---|---:|---:|---:|---:|---:|
| 1.1399 | 100 | 100 | 118 | 1024 | 160 |
| 1.1400 | 100 | 100 | 116 | 1024 | 160 |
| 1.1401 | 102 | 120 | 120 | 1024 | 160 |

All times in ms after target placement at onset 112. Each column of intervention times is a separate trial. We applied the archived uncoupled third-tick command with just the tip adhesion set to zero for 20 ms. All 128 applied numbers were checked. At fixed times, the short, long, short sequence held across all three angles. Relative to the first sampled touch it held at only one of eight new placements. A 2 ms shift moved the command schedule by 20 ms. This accounts for the nearby reversal without a need for a new policy. The 100 ms test at 1.1401 started before physical contact. It cannot be described as a response to that touch.

For the 100 ms intervention, both outer angles produced nine consecutive tip contact solves. At 1.1399 the actual input at 100 ms was high. At 1.1401 the tip signal was low at 100 and 120 ms and neither target appeared on any of the 110 sampled frames. Other sensors such as joint speed may still carry evidence.

Replaying the missing tip bit once at 120 ms changed arm 1 joint 7 torque request by -0.0235525 that tick. Replaying one segment inward instead gave its largest change at joint 6 one tick later (-0.0297401). Neither led to sampled recontact. Both placements where the sensor had already registered contact gave identical motor outputs to control throughout the ten checked ticks. These results establish motor sensitivity to an external correction. They do not establish benefit, autonomous recovery, or learning.

## Replay

From the repository root run `node kraken/routes.mjs kraken/results/wave-v1 waveMechanics 1` then replace waveMechanics with waveAngles, waveClock and waveBit in that order. See [mechanical](../../kraken/results/wave-v1/mechanics1.json), [placement](../../kraken/results/wave-v1/angles1.json), [clock](../../kraken/results/wave-v1/clock1.json) and [motor delta](../../kraken/results/wave-v1/bit1.json) recordings. Regenerate the charts with `python cajal/grove_mechanics_plot.py` using Pillow and Segoe UI. The solver observer reproduced all 45 original coarse records exactly. No genome or controller edits. The live swimmer still has its other circuitry. This is one posture in an offline simulator.

Next test whether a local pressure trace lasting until the next sample can preserve a brief contact without duplicating one already sensed. Compare unseen phases, a cut, and a displaced address. Check recovery and motor consequences separately.
