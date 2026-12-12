## 2026-12-12 — A real lateral spacing exit gives the bearing lead no recovery benefit

[Prediction, development screens and frozen fixture](0046-fly-rejoin-disturbance-prediction.md). Present bearing qualified on both mirrors at only 0.750 m/s on the coarse grid. A before-holdout midpoint screen on the same development pose qualified 0.625 and 0.750 m/s per component. At 0.875 m/s, both mirrors recovered but reached 79.5–85.0 mm of height error against the 50 mm limit. Commit `d39eb02f` froze the interval and every held-out world before the first matched run. The held-out components were 0.65625, 0.68750 and 0.71875 m/s with one fresh pose per checkpoint pair and both mirror sides.

All 42 worlds per arm stayed in the spacing band in the 100 ms before the impulse. At 1 s the lateral stimulus kicked one fly outward and sideways in the pair's live horizontal frame. The receding control used the same outward component alone and the stable control had zero impulse. The largest bearing change in the first 100 ms ranged from 17.30° to 19.20° for the lateral baseline, against 0.17°–0.43° for the receding baseline. Both arms used the frozen 1× first-placement rejoin reaction and the same motor, ideal current range, damping and safety policies. Only the direction of positive attraction used the 40 ms lead. This was a live feedback test.

| Matched worlds | Outward exits per arm | Recovered per arm | Median time from exit to first 100 ms hold, present / lead | Median post-event time in band, present / lead |
|---|---:|---:|---:|---:|
| Lateral (18) | 18 | 18 | 116.00 / 115.75 ms | 1,384.00 / 1,384.25 ms |
| Simple receding (18) | 18 | 18 | 66.50 / 66.50 ms | 1,433.50 / 1,433.50 ms |
| Stable (6) | 0 | 0 | — | 1,500.00 / 1,500.00 ms |

Each disturbed trial had exactly one outward excursion. Across both arms there were zero inward exits, timeouts or overshoot below 65 mm. Each arm passed all 42 arena and safety checks. The closest separation was 93.384 mm with each arm. The largest individual clearance loss with the lead was below 0.001 mm.

The paired median time saved was **0 ms**. Seventeen lateral trials tied at the 0.5 ms sample resolution and one gained 0.5 ms. All 18 receding trials tied. The matched lateral paths differed by up to 1.95 mm at recorded frames. The test exercised real, safe recovery and met all guardrails, while missing the 20 ms benefit bar. Close the 40 ms bearing-lead line for this motor and ideal current-range combination. Keep present bearing in the pair. The earlier 93.5% error reduction applies to the fixed-input replay.

Run from the repository root with `python fly/pair_assembly/test_rejoin_disturbance.py held-out fly/pair_assembly/rejoin_disturbance_fixtures.json <new-results.json>`. An independent run reproduced the held-out JSON byte for byte. The earlier bearing bench and paths also reproduced byte for byte. The shelf reaction's Python-to-JavaScript port error was 0.00000815.

[All held-out scores and paths](../../fly/pair_assembly/rejoin_disturbance_held_out.json) · [Flight page](../../docs/fly/index.html#rejoin-disturbance)
