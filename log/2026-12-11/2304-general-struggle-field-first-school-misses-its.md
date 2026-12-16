## 2026-12-11 23:04 — General struggle field first school misses its bar

[Pre-run prediction](2301-prediction-for-general-bodily-struggle-awareness.md). `python decide/struggle_school.py --seed N`, N=1,2,3, 800 updates per start, trained a single shared density-averaged field on synthetic inputs for wanting, motor command, desired and actual position, velocity and signed resistance. It receives no hand-coded pose error, stall threshold, gravity correction or scenario label at runtime. The scenario label provides the school target. A synthetic signal source is not an embodied sensor, and no reaction or motor is connected.

| Seed | 1x blocked negative / positive | 2x blocked negative / positive | 3x blocked negative / positive | Result |
|---|---|---|---|---|
| 1 | .41 / .42 | .29 / .45 | .42 / .46 | fail |
| 2 | .17 / .18 | .12 / .15 | .10 / .12 | fail |
| 3 | .30 / .23 | .33 / .22 | .37 / .20 | fail |

The prespecified bar was at least .65 in both blocked directions, at most .25 on each control and the prelude, at all 1x–3x. All three missed the blocked bar. Seed 1 also gave .38 for one direction of slow loaded progress at 3x, over the control bar. Some other controls stayed low, but the field did not reliably express the requested reaction. Each density used one placement and 40 held-out synthetic episodes per case, not 40 independent training starts. The 0.5x results and all six controls are in [seed 1](../../decide/results/struggle_field_s1_20261211.json), [seed 2](../../decide/results/struggle_field_s2_20261211.json), and [seed 3](../../decide/results/struggle_field_s3_20261211.json).

The class-based synthetic school has a serious generalization limit: each type of history occupies a narrow range of velocity and resistance, so a field could use a shortcut rather than learn consequences of action. It also did not test temporary pauses, recovery, action changes, real sensor noise, a body map or either live creature. No checkpoint is ready. Decision: improve the school with matched histories that vary one causal factor at a time and include transitions; inspect whether the field can represent both directions without relying on fixed force levels. Do not equate this isolated failure with inability to develop general bodily struggle awareness.

