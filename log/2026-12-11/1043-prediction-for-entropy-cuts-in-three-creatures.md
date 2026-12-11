## 2026-12-11 10:43 — Prediction for entropy cuts in three creatures

Run the existing Python creature rigs at density 1 using three shelf seeds and
two matched worlds, one for selecting cuts and one for validation. A cut
must preserve the measured body trajectory to 1e-8 and must not increase
intended information loss at the task readout. Use joint leakage across each
set of watched ports for the pruning pass.

The fly's climb and turn adder consumers use only x without the landing
brake. I expect the two y readout cuts to preserve flight. Biped fixed-speed
walking does not consume the mark readout, so I expect the cut there to
preserve walking. With a mark command I expect the cut to affect walking.
The seeing bug's two eye passes see reflected inputs. I expect removing the
reflected pass to change steering and the body's trajectory.

Probe reset circuits in parallel across held input combinations. Fly:
constant lateral target zero, scalar sum in [-0.25, 0, 0.25], nine
compensated splits, 32 ticks. Biped: same probes in mark mode, keep the
intended mark sum zero in fixed-speed mode. The inactive mark's splits are
counterfactual; its normal input is zero. Seeing bug: three bearings and
three target distances, 32 ticks. Distance is a nuisance for the bearing
readout under this test. Audit at component widths 0.0625 and 0.125.
