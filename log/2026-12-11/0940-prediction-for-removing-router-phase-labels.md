## 2026-12-11 09:40 — Prediction for removing router phase labels

Freeze the three mixed-reach curved models and use three new geometry
placements per model. Compare matched checks with and without the phase
mask at 128 leaves, 1× and 3× density, and full versus 75% reach.
I expect full reach to survive because the correct socket sits next to the
receiver. I expect at least one failure at 75% because sockets in adjacent
levels can come into range of the wider learned filter. Score fresh reads
and the same four live changes per address.

Ran `python ribbon/tree/router_school.py ribbon/tree/results/router_phase_20261211.json --phase-check ribbon/tree/results/router_mixed_reach_20261211.json`.
All 18 matched comparisons per reach passed in each mask condition,
including the predicted weak 75% reach. At each reach without phase
labels that is 2,304 fresh addresses and 9,216 live changes. The test
still uses geometric sockets and a driven root. [Raw results](../../ribbon/tree/results/router_phase_20261211.json)
