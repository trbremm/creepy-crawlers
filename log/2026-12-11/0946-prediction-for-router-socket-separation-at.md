## 2026-12-11 09:46 — Prediction for router socket separation at shorter reach

At 128 leaves, compare the distance to the intended socket against the
closest wrong socket, using the existing phase-check placements and
1× and 3× densities. Repeat with and without phase masking and at
100%, 75%, 62.5% and 50% reach. I expect at least one receiver at 50%
to prefer the wrong socket without the mask. If the intended socket
stays closest, check whether a single distance cutoff can retain every
correct socket and reject every competitor across placements.
Ran `python ribbon/tree/router_separation.py ribbon/tree/results/router_separation_20261211.json`.
Without phase labels, the intended socket remained nearest for all
1,524 receiver placements at 62.5%, but the worst distance margin was
0.0014, and the pooled correct and competitor distances overlapped
(0.5072 maximum correct versus 0.5002 minimum competing).
At 50%, a wrong socket was at least as close in 458/1,524 cases.
With phase labels at 50%, the furthest intended socket was 0.6303
and the nearest competing socket was 0.9658, leaving room for a
larger distance filter. Predict that setting the filter radius to
0.8, the rounded midpoint, will restore masked routing at 50% reach.

[Raw distance measurements](../../ribbon/tree/results/router_separation_20261211.json)

Loaded the three frozen curved mixed-reach checkpoints into
`router_school.Router`. Compared their saved radius with 0.8 using
`router_school.score` at 128 leaves, 50% reach, placements 3521–3523,
densities 1× and 3×, both phase settings, and every other weight fixed.
With phase labels the change lifted fresh reads from 38 to 2,304 out of
2,304 and live changes from 152 to 9,216 out of 9,216. Without phase
labels, the wider filter got zero exact trials.
[Radius check](../../ribbon/tree/results/router_radius_20261211.json)
