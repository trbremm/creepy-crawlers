# Two signals on a shared Pascal tree

![Measured leakage by phase and change point](../../../docs/volume/pascal-modes.svg)

[Prediction](../../../log/2026-12-12/2337-prediction-for-four-ways-to-stagger-wants.md) and [outcome](../../../log/2026-12-12/2339-spatial-and-temporal-staggering-through-a.md).

## Reproduce

From this directory run the following with Python 3.13, NumPy and CPU PyTorch 2.6.

    python modes.py
    python sweep.py
    python verify.py
    python render.py

The first two commands regenerate the saved data. Verification also works from the saved files and replays a subset of event strings with the actual counters. The chart is generated from the two score files. The replay uses the repository's existing three twoway parts. No new training.

## Where the signals go

Each of 256 windows carries two independent signed deviations from neutral drawn uniformly on [-1,1] with RNG seed 2026121237. Each holds for eight ticks. The first carrier is cos(x) cos(t), with one full spatial and temporal cycle. The second carrier shifts x, t, both or neither by one quarter cycle. When both amplitudes are equal and both offsets are present the sum is a travelling wave, cos(x-t) times the common amplitude. A matched decoder knows the carriers and transport delay. The separate control uses two independent trees at the same phase.

One scalar mixture enters the shared tree. The grid has 24 half-column samples around 12 output columns. Each of two stages shifts one half-column in either direction and delays one tick. The two intermediate rings carry a sample for one tick. The center paths merge by averaging. Endpoint means are combined with multiplicities 1, 2, 1. Apply tanh after each stage or use linear propagation. The batch implementation explicitly shifts frame streams and removes the two ticks of latency at readout. These rings have no persistent recurrent state. The shape reuses the [earlier Pascal layout](../shift/README.md). It is a geometric circuit, with no per-location weights.

Project the output onto each matched carrier per tick and divide by a unit calibration tone measured alone. Each decoder has a bank of 24 signed comparators with uniformly stepped thresholds from 0 to 4. A threshold crossing in magnitude emits an up or down event on that tick, silence holds. Each lane uses [decide.integrator.Counter](../../../decide/integrator.py) with its standard probe, 16 slices, initialized at the midpoint. Subtract the measured midpoint and average the final signed changes across thresholds, scaled by 4/8. Each channel has its own readout bank. Only the tree is shared. Reset the counters for each cycle. Identical eight-tick strings share a computation because the initialized state and dynamics are identical. The exact count control uses the same events. The analogue control averages the projections directly.

## Measurements and limits

scores.json holds per-channel RMS recovery error against input and RMS leakage against sending the same channel alone. Choice means which signed input is larger, ties worth half. It is a diagnostic only. The first 10 rows per stage use a linear tree, followed by 10 with tanh. Each arrangement alternates steady and halfway changes. sweep.json switches B after ticks 1 through 7, with 8 denoting no change. Only A leakage is scored there. The bypass replaces the tree with the two pointwise activations. trace.npz stores the two input draws and unique event patterns. output1 through output3 store nominal-density relay changes and decoded pairs in the same row order.

Counter density varies from 0.5 to 3 times with one placement per checkpoint per density, standard unjittered 1x and .05 jitter elsewhere. The geometric tree and thresholds stay fixed. The test assumes known phase and frame boundaries. It does not establish learned multiplexing, continuous asynchronous integration, or a live animal's ability to prioritize needs.
