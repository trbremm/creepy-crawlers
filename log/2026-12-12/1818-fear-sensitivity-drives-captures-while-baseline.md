## 2026-12-12 18:18 — Fear sensitivity drives captures while baseline changes the food tradeoff


[Prediction](1815-prediction-for-crossing-baseline-caution-with.md) · [Code and replay](../../decide/ATTENTION_GATES.md#separate-baseline-from-the-change-with-fear) · [Scores](../../decide/results/attention_gates/fear_cross/scores.json) · [Paired contrasts](../../decide/results/attention_gates/fear_cross/summary.json)

![Response curves and survival](../../decide/results/attention_gates/fear_cross/fear_outcomes.svg)

The isolated test passed on 256 fixed inputs including 32 with zero fear. The two original flee channels came through exactly. Live test on the same frozen seed 29 pair, two body boards, 128 fresh worlds shared across arms and boards, 1024 trials of up to 120 seconds. All arms use plain rest. New fear_cross.py uses gate_transplant.py with an alternate board to recombine the two frozen outputs and disable the teacher. Nine tests passed. Existing library/lib.py reported a file handle warning on hold metadata.

| Arm | Baseline / response | Food per run | Caught | Starved | Survived | Life (s) | Points |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | Plain / strong | 10.434 | 28 | 52 | 176 | 107.77 | 8.871 |
| B | Spatial / strong | 8.898 | 24 | 74 | 158 | 104.39 | 6.984 |
| C | Plain / weak | 9.570 | 210 | 3 | 43 | 62.10 | 5.410 |
| D | Spatial / weak | 11.379 | 144 | 22 | 90 | 86.84 | 8.137 |

The weak response increased captures on both boards and both baselines. Its average effect was +59.0 percentage points (95% interval +54.3 to +63.7). Starvation declined by 19.7 points but lifespan fell 31.6 seconds. Early capture competes with starvation. The higher baseline reduced captures by 13.7 points on average, with most of that protection in the weak-response arm. C never exceeded half flee in 159188 live ticks. B hit the upper clamp on 45380 of 267337 live ticks (16.97%). No other arm clipped. This is a crossover of signals before saturation, so clipping can contribute to the observed interaction.

The higher baseline cost 1.54 food items per run with strong response and gained 1.81 with weak response. Both signs held on each board. Interaction D-C-B+A was +3.34 food (2.35 to 4.35) and +4.61 points (3.23 to 6.06). D-A scored -0.73 points (-1.77 to +0.31). The earlier spatial points lead did not repeat. Intervals use 10000 paired world resamples retaining both boards. Only one selected training seed. No shelf change.

Next separate saturation from the effect of the baseline itself. Try the same response expressed as a fraction of available headroom. Verify both original endpoints before fresh live tests. Keep these additive results as the comparison.
