## 2026-12-12 18:12 — The transplanted flee gate changes food and danger


[Prediction](1810-prediction-for-crossing-flee-and-rest-in-seed-29.md) · [Run and verify](../../decide/ATTENTION_GATES.md#transplant-the-two-outputs) · [Scores](../../decide/results/attention_gates/transplant/scores.json) · [All contrasts](../../decide/results/attention_gates/transplant/summary.json)

![Paired outcomes](../../decide/results/attention_gates/transplant/outcomes.svg)

Live closed loop. One previously selected frozen plain/spatial training pair (29), two eye and fear-cell boards, 128 fresh worlds shared across both boards and all four arms. The 1,024 runs lasted up to 120 seconds. New script gate_transplant.py crosses the two channels from the creature's own fields, keeping the other wiring fixed. Six offline checks passed including serving parity and hand teacher disabled. Existing library/lib.py emitted the hold metadata file warning again.

| Arm | Flee / rest | Food | Caught | Starved | Survived | Mean life (s) | Mean points |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | Plain / plain | 2444 | 30 | 70 | 156 | 103.63 | 7.594 |
| B | Spatial / plain | 2918 | 144 | 12 | 100 | 86.20 | 8.352 |
| C | Plain / spatial | 2521 | 37 | 57 | 162 | 103.86 | 8.012 |
| D | Spatial / spatial | 2790 | 137 | 11 | 108 | 81.52 | 8.008 |

The spatial flee swap increased food and capture and reduced starvation on both boards with both rest partners. Averaging the two rest partners gives +1.45 food per run (95% paired bootstrap 0.85 to 2.07), +41.8 percentage points captured (35.9 to 47.5), -20.3 points starved (-24.0 to -16.4) and -19.9 seconds alive (-24.6 to -15.2). Rest's average effect on food was -0.10 (-0.64 to 0.43). Ten thousand draws resampled whole worlds with all arms and boards. These intervals describe world variation conditional on this one model pair.

The points prediction failed. Mean B-A was +0.758 (131 wins, 17 ties, 108 losses), D-C -0.004 (119/20/117), C-A +0.418 (116/27/113), D-B -0.344 (108/27/121). Interaction -0.762 (-2.156 to 0.637). Flee averaged +0.377 (-0.455 to 1.230), rest +0.037 (-0.754 to 0.809). D-A reversed between boards (+1.234 and -0.406). No clear score winner. C and D differed by one total point. D ate 269 more items and incurred 54 extra deaths at five points each.

Post hoc observation from alive one-second samples after startup. For fear below .05 then above .6, mean flee commands were .035 then .956 in A and .329 then .448 in B. Inputs differ across trajectories and commands lag current fear. This suggests testing whether high baseline avoidance or weak response to approaching danger matters more. Cross those two changes on new worlds before attributing the tradeoff to either. Keep the shelf unchanged.
