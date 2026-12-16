## 2026-12-11 — Rolling motion shortfall

Prediction before running. The Sphero bench on main should distinguish a brief impact from sustained loss of motion by comparing the measured forward speed with the unimpeded motor response. Reuse the frozen effort cell to accumulate this deficit. Compare it with the existing acceleration threshold on matched free, finite-target and wall trials across three launch speeds and three noise seeds. Expect the acceleration threshold to detect first contact quickly and the shortfall cell to stay high against the wall, with no sustained alarms on free rolls or single impacts. Use contact truth only for scoring.

Based on GitHub main at a32e0899. The Sphero bench keeps its speed-and-heading command interface and swept contact solver. Its shortfall trace reuses the clear-floor motor response and the browser shelf effort cell. The raw BOLT bench is linked from the Sphero page and keeps its left/right motor controls, lag forecast and mechanical work display.

The passive bench ran 27 deterministic trials: three fixtures, speeds 0.42, 0.62 and 0.81 m/s, and three fixed noise-seed/cell-seed pairings per speed. [Raw traces](../../sphero/results/motion-shortfall-2026-12-11.json).

| Fixture | First contact spikes within 100 ms | Sustained shortfall |
|---|---:|---:|
| Free roll | 0/9 false alarms | 0/9 |
| Single impact, 15 g moving-away target after contact | 0/9 | 0/9 |
| Sustained wall contact | 9/9 | 9/9 |

Wall spikes appeared 2–10 ms after contact. Sustained shortfall appeared after 162–370 ms and was active in all 180 sampled frames from 0.4 to 0.8 s after first wall contact. The spike threshold flagged 3 of those 180 frames. The 8 m/s² threshold missed the light, finite-mass impacts, so it cannot serve as a general impact detector. Neither signal changes the controller in this experiment. Match the no-contact reference to measured hardware before adapting a reverse policy.

Reproduced all 27 rows from `sphero/check-motion-shortfall.mjs`, ran the seven contact and shortfall assertions, and reran the raw BOLT regression suite.
