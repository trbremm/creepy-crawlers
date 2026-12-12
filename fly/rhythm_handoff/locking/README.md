# Keeping two wants distinct through phase drift

![Recovery and staggering measurements](../../../docs/volume/pascal-lock.svg)

[Prediction log](../../../log/2026-12-12/2352-prediction-for-self-synchronization-in.md) and [findings](../../../log/2026-12-12/2355-phase-tracking-in-the-shared-pascal-tree.md).

## Replay

Run python verify.py here with Python 3.13, NumPy and CPU PyTorch 2.6. It checks causality, the exact sign and equal-amplitude ambiguities, scores and a real counter replay. To regenerate all scores use the following commands in this directory.

    python lock.py
    python selection.py
    python adaptive.py
    python stress.py
    python identity.py
    python identity.py holdout
    python delay.py
    python transfer.py
    python render.py
    python verify.py

## What carries the signal

The [previous tree and integration bench](../modes/README.md) supplies the two-stage nonlinear Pascal fan and the trained twoway_s1, s2 and s3 counter volumes. On each cycle two signed wants A and B drive a shared scalar field. The signals are A cos(x-u) cos(t-a) and B sin(x-u) sin(t-b). The phase coordinates u, a and b move the spatial frame and each temporal carrier. There are eight samples per cycle. Except in the continuous test, phases are held during each cycle.

The receiver starts aligned. It knows the nominal cycle length, boundaries, orientation, unit calibration and transport latency. It sees only the mixed tree output. Phase for cycle n is set before sample one of n, using history through n-1. The matched readout multiplies by the predicted carriers. Existing signed comparator banks and separate reset counters integrate each message over the cycle. Phase memory persists. The true-phase control alone gets the generating angles. Phase tracking is a geometric scaffold with fixed gains. No learning of synchronization, start from arbitrary phase, continuous clock recovery or live creature behavior is claimed.

## Receivers and controls

- lock.py stores first-harmonic activity on two 12-site rings. Coupled tracking reads the clockwise and counterclockwise components, squares their complex projections to remove sign, then shares the two corrections between the spatial and temporal rings. It assumes a common timing shift. Local tracking fixes the spatial axes and reads each phase separately. Reset discards phase history before each correction. Fixed stays at startup.
- selection.py compares the fractions of mixed energy explained by the two receivers over the last six cycles. It has no scenario label. The selected receiver failed when both forms of drift occurred together.
- adaptive.py represents all three angles as circular fields. A small perpendicular residual from each matched component tells the receiver how its carrier missed. A damped least-squares step with ridge .0003 updates three phases from those two errors. The position correction is .82 of that step. Velocity memory keeps .98 of the previous velocity and adds .16 of the step. Cut removes velocity only. The rings encode angle by construction. The update is algebraic, with no trained solver and no dependence on counter outputs.
- stress.py interpolates the phases within an eight-tick cycle and separately checks equal wants. identity.py and its holdout compare alternating and blocked amplitude ratios. delay.py changes only when the message envelope updates. transfer.py reverses the late channel and tests smooth source changes. No carrier pilot or synchronization bit is added.

## Reading the scores

Each sequence has 128 cycles. The synthetic wants are independent uniform draws on [-1,1] except during the specified prefix tests. Scores are RMS error across both channels and the fraction choosing the larger signed input, excluding tied inputs and giving a tied output half credit. Main results average the per-stream, per-checkpoint metrics. The same inputs are shared between receivers and checkpoints. The phase metric is the larger of the two angular errors between normalized true and estimated signed carrier patterns. Lock is the first of three consecutive cycles within five degrees at or after cycle 48. Use that latency for jump rows only.

scores.json uses seeds 4193-4195. selection.json uses 12731-12733. adaptive.json repeats those streams and adds 38621-38623 with new drift rates and directions. Joint drift starts at 3 spatial and 2 temporal degrees per cycle. Relative drift moves only B's time axis, reversing halfway. The noisy condition adds independent Gaussian samples of standard deviation .01 to the fan output. stress.json uses 49061-49063. identity.json uses 49061-49072. holdout.json uses 50181-50192. delay.json uses 61081-61092. transfer.json uses 72811-72822. Each panel cycles through three drift schedules. The eight-tick cycle is a simulation unit.

For prefix comparisons only the 88 cycles following the manipulation are scored. Both wants return to the same independent, simultaneous inputs across arms. A swap means lower RMS with the two target columns exchanged. Passing means RMS below .15 in every checkpoint. These tests keep the three counter checkpoints at nominal density. The geometric tracker has a fixed number of phase bins. The earlier counter density test does not qualify this tracker at other densities.
