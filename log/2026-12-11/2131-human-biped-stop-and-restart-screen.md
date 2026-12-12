## 2026-12-11 21:31 — Human biped stop and restart screen

Ran `BODY=human python biped/stop_probe.py` with MuJoCo 3.3.7, Gymnasium 1.2.3, the human layered board and `gains_layers_s1_human.json`; flat ground, no effort layer or added pruning. Protocol and prediction: [2128](2128-prediction-for-biped-sudden-stop.md). Raw 10 Hz position, velocity, command and squared actuator command traces: `biped/results/stop_probe_20261211.json`. Three trained adder seeds x three matched fresh worlds, plus exact-adder control in the same three worlds. Each pair differs only in the command between 3 and 5.5 seconds; then both command 0.8 m/s.

| Board, command | Trials | Falls | Displacement 3.0-5.4 s | Mean speed 5.0-5.5 s | Mean speed 7.5-8 s | Mean squared motor command 3.0-5.5 s |
|---|---:|---:|---:|---:|---:|---:|
| Shelf, continuous | 9 | 0 | 1.383 m | 0.597 m/s | 0.640 m/s | 0.319 |
| Shelf, stop/restart | 9 | 0 | 0.851 m | 0.238 m/s | 0.533 m/s | 0.360 |
| Exact, continuous | 3 | 0 | 1.446 m | 0.630 m/s | 0.664 m/s | 0.300 |
| Exact, stop/restart | 3 | 0 | 0.910 m | 0.269 m/s | 0.560 m/s | 0.390 |

Shelf stop-window final speed by trained seed: 0.261, 0.203, 0.249 m/s; restart-window speed 0.568, 0.499, 0.532 m/s. Mean speed in 2.5-3 s was 0.474 m/s for shelf and 0.507 for exact. The stop reduced travel by 0.532 m against matched continuous walking, but the body did not stop in the allotted 2.5 s. Restart increased speed, with no falls; it had not recovered the continuous control's speed by the final half-second. Squared command is only an actuator-demand proxy, not mechanical work or metabolic energy; samples are 10 Hz. Falls before 3 s: zero. No claim about mark navigation, slopes, loads, field adders, 0.5x density, or sustained full rest follows from this flat 1x screen. One trained gain set, three weight seeds, and three world initializations are not a broad reliability estimate. Prediction: reduced speed and distance yes; complete stop no; restart without falling yes, though final speed lags.

Next: test a stop-specific, feedback-based body/goal layer or mark-target approach against this baseline using matched worlds, preserving restart and motor demand as separate outcomes; validate on held-out worlds and speeds. The recent task-dependent pruning result means fixed-speed cuts cannot automatically be applied to mark navigation, and the tentacle result warns that lower motor demand alone is not success.
