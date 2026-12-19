# Does a matched eye opening separate the two contact histories?

Prediction before running. The [window test](0521-kraken-pressure-windows.md) shortened B's first contact under one positive exposure at tick three, with a different negative magnitude. Follow L231 and the [Historian swap witness](../2026-12-17/2157-swap-witness.md). The Pandora storage-pressure lead has no matching eye operation. Use the actual tanh receptor in docs/kraken/free.js and leave the controller unchanged.

Calibrate sensitivity from a disconnected recording of each history, only to set the signed eye opening on the third tick after the first touch. Compare both histories at each of +/-0.5, +/-0.95 and +/-0.99999, disconnected and native. Preserve A, B and C with onsets 112, 114 and 116. Require matching poses, velocities, motor commands and contact through the preceding tick. Check that the pressure trace itself is unchanged. Record the first command change, first uninterrupted contact, occupancy over 25 samples, and later returns to that side. Require replay of the archived off and native contact tapes.

Predict B stays below ten consecutive samples for +0.95 but not -0.95 at all three onsets. Expect matching signed openings to reproduce the same contact tape across histories even when the internal pressure signs differ. A single mismatch challenges sufficiency at that precision. If the high positive level alone works, the original finding depends on near saturation. These are imposed settings for testing a motor pathway, not learned timing.

## First result and prediction before the motor swaps

The +0.95 opening gave B three samples at every onset. The matched negative held for 48, 43 and 39. The very first changed command was on the sample of separation. Is one arm sufficient?

Hold B's approach fixed with the original positive history, disconnected versus native tick three. Take the actual motor requests on that one tick from each, transplant one arm at a time into the opposite branch, and let the intact loop continue. Determine which segments touch the target one sample earlier from the simulator contact list. Predict the touching arm alone suffices to remove contact on that tick at all three onsets, and restoring its original request will prevent immediate separation. Score the next 25 samples separately. Include full request exchanges to check that the first separation travels with commands. These are imposed causal cuts, never a motor policy.

## Before isolating the last actuator

The one-arm swaps implicated only zero-based arm 1. The previous sample had just its segment 7 in contact at all three onsets. Predict a swap restricted to the suck request for this one segment is sufficient in both directions. Compare the complementary exchange of every other motor request. Predict zero immediate flips from that complement. Check whether the full 110-sample records also transfer. Replay and compare every prior arm condition.

## From the eye to a single adhesion command

[Phone chart](../../kraken/results/wave-v1/motor.png) and [motor requests and contact records](../../kraken/results/wave-v1/motor1.json). The simulator uses eight torque and eight adhesion commands per arm. Arm and segment indices start at zero. The tip is adhesion actuator a7 on arm 1 in the eight-link model from docs/tentacle/tent.json. Native here means gain 4 with the visual pressure connection enabled for one tick only. The uncoupled branch still receives vision.

| B onset | Off | +0.50 | +0.95 | -0.95 | Native positive | Tip alone zeroed | Tip alone restored during pulse | Other 127 exchanged into off |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 112 | 47 | 46 | 3 | 48 | 3 | 3 | 46 | 47 |
| 114 | 43 | 43 | 3 | 43 | 3 | 3 | 43 | 43 |
| 116 | 39 | 38 | 3 | 39 | 3 | 3 | 38 | 39 |

All durations count consecutive 20 ms samples. Across 144 balanced runs, equal imposed openings gave identical contact tapes between histories in all 54 nonzero matched pairs. Commands changed at tick three. The off and native tapes reproduced the originals. Positive 0.99999 also gave three samples in B, negative 0.99999 held like negative 0.95. At 112 the off and negative B cases had one later return, the two larger positives none. No short hold in A or C. C stayed in contact to the last sample, which censors duration. Matching the eye setting is sufficient here for sampled contacts. It does not show interchangeability of internal pressure states in general.

At tick three in B all 64 torque requests were identical across the positive exposure and off branches. Adhesion changed across all eight arms. At the one touching segment the requested adhesion fell from 0.15463, 0.16279 and 0.15185 to zero. Exchanging only that number exchanged immediate separation in both directions across all three onsets. Exchanging everything except it never did. Each full command swap gave the same tape as the tip-only swap. Every short condition in this motor panel had 3/25 touch occupancy and every long one 25/25. The 60 original arm runs replayed exactly in the expanded 72-run panel.

The prediction about the full donor tape failed in the restoring direction at 112 and 116. Even restoring every command for that one tick left the exposed branch one sample short. Later internal effects remain possible. No command was clamped afterward. This is a causal path in one posture with engineered eye coupling, a selected pressure history and externally timed interventions. It shows neither deliberate release nor a learned choice of timing.

## Replay

Run `node kraken/routes.mjs kraken/results/wave-v1 waveBalance 0` and repeat for IDs 1 and 2. Run `node kraken/routes.mjs kraken/results/wave-v1 waveMotor 1` then `python cajal/grove_motor_plot.py` with Pillow and Segoe UI. The original waveWindows panel replayed unchanged on all three hosts. The initial snapshot-only gain edit failed the simulator birth check. As in the gain study the evaluator now sets the shared receptor sensitivity for the trial and restores it on exit. No creature or genome changed. Next check whether the tip loses adhesion on the earlier ineffective ticks as well, separating motor recruitment from mechanical susceptibility.
