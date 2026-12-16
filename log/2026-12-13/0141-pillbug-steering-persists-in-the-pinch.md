## 2026-12-13 01:41 — Pillbug steering persists in the pinch


[Prediction](0138-prediction-for-pillbug-escape-and-steering.md) and [version check](0140-pillbug-replay-mismatch-and-curl-cost-prediction.md). Run node pillbug/escape-history.mjs with Git history available. [Runner](../../pillbug/escape-history.mjs) loads sim.mjs from 79f8d87f with local dependencies and checks intact positions and turns tick by tick against the uninstrumented module. All nine original arrivals, routes and contact counts match the archive. [Runs and 50 Hz traces](../../pillbug/escape-history.json). These are reused live simulations.

The prediction of indecision failed. At 0.98 C with checkpoint 3 the animal held a negative turn, pressures 0.751 and 0.811, zero speed at 3 s and a turn of -0.681 at 10, 20, 30 and 40 s. It was the sole failure among nine crossed approach/checkpoint pairs at that width. At 6, 10 or 20 s, adding -0.1 once freed it, +0.1 never did, and either 0.5 magnitude freed it. Reflections with exchanged pulse sign matched. These interventions reuse one pinned trajectory.

Across the six closed fixtures the original went around 5/6. Clearing steering state before every step gave 0/6 while all three 1.05 controls still went through. Keeping passive accumulation but hiding the previous turn from the fitted field gave 6/6, some slow (30.54 s). The school teacher includes persistence and the join carries 0.972 of the prior turn. The route emerges from repeated steering and movement. No evidence here of measuring time stuck.

Current simulation went around 6/6, C reaching cover at 9.84 s. Setting only curl cost to zero restored the stall and all nine original arrival times at reported precision. Current 1.05 A detours too. The cost changes the path even on smooth ground. It does not establish improved gap judgment.
