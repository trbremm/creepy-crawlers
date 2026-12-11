## 2026-12-11 09:40 — Prediction for phase-free training at shorter socket reach

Frozen mixed-reach models passed without phase labels at full and 75%
reach. Train a fresh curved arm without phase labels at 62.5%, 75% and
full socket reach, keeping seed, density, training budget and test
unchanged. Expect to retain full and 75% reach, with 62.5% improving
on the earlier 8/12 exact model/density combinations at 128 leaves.
At 50%, expect at least one seed to miss exact routing.

Ran `python ribbon/tree/router_school.py ribbon/tree/results/router_phase_free_20261211.json --phase-free`.
Two seeds retained full and 75% reach at every density. The third failed
at both reaches and every density at 128 leaves. At 62.5% only four of
12 model/density combinations were exact, down from eight. At 50% none
were exact. This arm changed the reach curriculum and removed the phase
mask at the same time. It does not isolate which change hurt training.
The best verified recipe remains mixed-reach training with the mask
followed by mask-free inference in the tested range.
[Raw results and weights](../../ribbon/tree/results/router_phase_free_20261211.json)
