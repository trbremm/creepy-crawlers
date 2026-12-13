## 2026-12-12 23:39 — Spatial and temporal staggering through a Pascal ring tree

[Prediction](2337-prediction-for-four-ways-to-stagger-wants.md) and [replay, controls and chart](../../fly/rhythm_handoff/modes/README.md). Fixed synthetic signal experiment. A geometric Pascal tree carries the mixture. Separate matched projections feed the existing two-way volume counters. Means below cover two channels and three frozen checkpoints at nominal counter density. Smaller RMS is better. Choice scores which input was larger across 256 matched pairs.

| Offsets | Nonlinear leakage before spikes | Relay leakage | Relay recovery error | Choice |
|---|---:|---:|---:|---:|
| Neither | .5659 | .5328 | .5331 | 50.0% |
| Spatial | .0576 | .0610 | .0746 | 99.0% |
| Temporal | .0573 | .0617 | .0771 | 98.0% |
| Both | .0239 | .0357 | .0679 | 98.8% |
| Separate trees | 0 | 0 | .0724 | 98.4% |

The linear analogue control recovered both inputs to numerical precision with any stagger. After nonlinear processing and relay integration all three staggered arms passed both bars in every start at 1x. They also passed at half, double and triple counter density. The highest leakage over those staggered cases was .0720 and highest error .1146. The unstaggered control failed in every start. The combined offset minimized leakage among shared arms. Spatial alone had a slight choice advantage. The separate-path calibration and readout still leave recovery error despite zero interference.

The halfway change failed to expose the expected temporal weakness. Sine times cosine sums to zero over half a cycle. Changing B after tick 2 instead drove time-only A leakage to .1092, versus .0532 halfway. Both offsets held it at .0300 and .0291. Removing the fan while retaining the two activations gave .0324 at tick 2 with both offsets. Most of this benefit came from staggering. Check whether the separation survives drifting phase references before asking a body to depend on it. This lead uses engineered carriers and synchronized resets. It is distinct from learning the encoding.
