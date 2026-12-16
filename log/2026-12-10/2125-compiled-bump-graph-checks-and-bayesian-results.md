## 2026-12-10 21:25 — Compiled bump graph checks and Bayesian results

[Fixed protocol](2122-pre-run-compiled-bump-graph-and-bayesian.md). Cloud run:

```sh
/workspace/work/motor-venv/bin/python volumes/run_probe.py --lean /workspace/work/lean-4.8.0-linux/bin/lean walk/results/soft_dodge_20261210T201523577046Z.json
```

Lean 4.8.0 checked integer arrow seam involution, aligned cancellation, a misaligned counterexample, silence before input arrival, and the earlier-tick condition on a positive-delay return. The runner generated concrete Lean checks from the graph JSON. Independent Python assertions also checked matching ticks, one-tick return and rejection of a zero-delay return. These checks cover path semantics. The shelf measurements apply to the actual relay on the sampled inputs.

The exact open graph canceled perfectly, had gain 1 on all three directions and zero perpendicular response, with first peak at 1 tick. The shelf canceled equal inputs at the join relative to its own silent output at every density, but had a large mismatch in transmission across axes.

| Open shelf density | X projected gain | Y projected gain | Diagonal projected gain | Diagonal perpendicular gain |
|---|---:|---:|---:|---:|
| ½× | 1.271 | 0.149 | 0.692 | −0.634 |
| 1× | 1.098 | 0.166 | 0.737 | −0.493 |
| 2× | 1.098 | 0.163 | 0.767 | −0.520 |
| 3× | 1.031 | 0.151 | 0.710 | −0.480 |

The exact return (gain 0.65) amplified the pulse to 2.857 equally in every direction and remained silent with zero input. Closing the shelf path amplified X to 2.416–3.430 while Y remained at 0.155–0.175. Raw shelf silence RMS was 0.0057–0.0137 open and 0.0143–0.0757 closed. A uniform gain cannot straighten this readout.

**Bayesian response.** 48 prior bump encounters, 96 paired intervention rows. Yaw outcome is 0.6 s baseline-subtracted yaw in radians. Lower MAE and higher mean log predictive density are better.

| Held out by | Basic MAE | With grip and phase MAE | Basic log density | With grip and phase log density |
|---|---:|---:|---:|---:|
| Controller | 0.0366974 | 0.0360529 | 1.5775149 | 1.6036284 |
| Body seed and gait-phase pair | 0.0327776 | 0.0332158 | 1.7256996 | 1.7243220 |

The phase model met the primary comparison by a small margin and did not improve the second split. No general transfer claim. The JSON exports each fold, posterior and prediction. It labels the temporal plant transitions as unfitted and the short-horizon response as fitted. Verified both DAGs and independently recomputed every fold and prediction.

**Artifacts.** [Compiler graph, calibration, Bayesian network and per-case estimates](../../volumes/results/bump_graph_20261210T202409734471Z.json), [temporal graph](../../volumes/results/bump_temporal_20261210T202409734471Z.dot), [fitted response graph](../../volumes/results/bump_response_20261210T202409734471Z.dot). JSON SHA-256 `058429b3047378c5e17a138142c22e8d049e301c84cc5faa9312c1cd4314adaf`.

**Next abstraction.** Keep semantics and calibration at the sockets. Reserve the spatial arrow for its direction in the body and use independent field modes for different streams. Compare shared, deliberately opposite, and orthogonal modes at equal scale, with fixed socket geometry and rotations. Put the half-turn inside a shared mode and measure leakage between different modes at the receiving volume before introducing gain adaptation.
