## 2026-12-10 23:35 — Exact product traces fit lines and quadratics from samples

Ran the [fixed protocol](2330-pre-run-streamed-line-and-quadratic-fitting.md) with `python volumes/curve_fit_probe.py` on cloud compute. [Raw per-stream inputs, coefficient readouts and predictions](../../volumes/results/curve_fit_20261210T223257718959Z.json). There were nine coefficient draws per degree across seeds 11, 29 and 47. Arms reused those fixtures, and the 189 runs are paired comparisons rather than 189 independent draws.

| Basis and trace | Streams | Checkpoints | Maximum absolute error against least squares |
| --- | ---: | ---: | ---: |
| Line, fixed | 36 | 108 | 5.651e-6 |
| Line, fading | 27 | 99 | 1.266e-9 |
| Supplied square, fixed | 36 | 108 | 6.196e-6 |
| Supplied square, fading | 27 | 99 | 4.357e-9 |
| Internal square, fixed | 36 | 108 | 6.196e-6 |
| Internal square, fading | 27 | 99 | 4.357e-9 |

All 3,105 queried predictions across 621 checkpoints passed the 1e-4 bar. Sample reversal preserved the exact outputs of all 27 fixed clean runs. Replacing the supplied square with the graph's square preserved exact outputs in all 63 matched pairs. Both JavaScript runners checked 3,105 predictions and had maximum differences of 5.55e-16 from exact Python rounded to floats.

| Noise fixture, sample 64 | Fixed mean held-out RMSE to truth | Fading mean held-out RMSE to truth | Fading wins |
| --- | ---: | ---: | ---: |
| Line, stationary | 0.00472 | 0.01025 | 1/9 |
| Line, switched | 0.30057 | 0.01026 | 9/9 |
| Quadratic, stationary | 0.00633 | 0.01050 | 2/9 |
| Quadratic, switched | 0.32617 | 0.01508 | 9/9 |

Fading already beat the fixed trace in all nine draws of each degree at the first post-change checkpoint, eight samples after the switch. With memory decay fixed per sample, the fitter tracks changes in the curve at the cost of discarding informative older observations on stationary data.

The coefficients are computed inside the circuit. The host supplies the sample and settle clocks, then reads output and compares against NumPy. Each checkpoint spends 96 ticks settling from zero, followed by five query ticks with held coefficients. The exact runner can now return raw rational values for streaming callers so that the probe avoids formatting large temporary fractions every tick. Two descriptor construction errors (operand list type and a name collision) and the large-fraction formatting limit were fixed before collection. No criteria or fixture changes were made. This bench used a conditioned, well-spread basis and hand-wired scalar primitives. Density, spatial placement, learned products, and success under clustered inputs are open.

`python volumes/check_engine.py` passed seven existing checks. The [method page toy](../../docs/method/index.html#curve-fit) replays seed 11, draw 0. Generated it with `python volumes/curve_fit_probe.py --replay-from volumes/results/curve_fit_20261210T223257718959Z.json`. Headless Chromium checked both bases and fixtures at all five checkpoints, including canvas redraw. The next spatial test can freeze the solver and replace one exact product trace with a density-averaged port implementation.
