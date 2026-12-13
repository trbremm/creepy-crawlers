## 2026-12-12 23:50 — BOLT timing screen on passive rocking toy

[Prediction](2350-prediction-for-bolt-balance-timing-screen.md). Ran python sphero/balance_timing.py > sphero/results/balance-timing.json. [All ratios](../../sphero/results/balance-timing.json). Four seconds of closed-loop toy dynamics with one initial kick, one handwritten velocity feedback gain scaled to each frequency. Final second RMS angle divided by passive RMS. Each deterministic comparison ran once. Jitter seeds 0 through 99 permute twenty zero and twenty 80 ms delays.

| Hz | 5 ms local | 100 ms immediate | 100 ms + 40 ms | jitter median | jitter worse than passive |
|---|---:|---:|---:|---:|---:|
| 1 | .00091 | .000081 | .000049 | .000139 | 0/100 |
| 2 | .00000050 | 2.39e-10 | .197 | .048 | 2/100 |
| 3 | 6.56e-10 | 13.14 | 393.62 | 1123.22 | 100/100 |

At 3 Hz even cadence alone hurt. Large ratios reflect near-zero passive residual (0.0000644 rad). Fixed delay left about 0.0254 rad RMS. This does not establish divergence or a BOLT threshold. At 2 Hz jitter sometimes improved over fixed lag and occasionally worsened past passive. One ideal oscillator, noiseless velocity and unlimited control. No measured hardware or firmware model. Next measure free rocking and packet intervals together, then command timing separately. Host receipt times alone cannot measure end-to-end delay. Compare against a retuned remote rule before assigning local control.
