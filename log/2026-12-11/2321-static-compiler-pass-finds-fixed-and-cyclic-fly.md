## 2026-12-11 23:21 — Static compiler pass finds fixed and cyclic fly modes

[Initial prediction](2318-prediction-for-static-feedback-analysis-of-a.md) · [two-cycle prediction](2320-prediction-for-two-tick-feedback-modes-in-fly.md) · [port prediction](2320-prediction-for-fly-two-cycle-at-the-field-port.md). `python volumes/check_criticality.py` and `python volumes/criticality_report.py volumes/boards/fly.json --seed N --out <new-file>` for N=1,2,3. The compiler builds the existing five-adder board at density 2; no weights or runtime are changed. This is clamped zero input, one zero initial state and one frozen exported placement for each of three trained checkpoints, not three body runs.

| Seed | Attractor found | Period | Local radius | Largest singular value | Output arrow phase difference |
|---|---|---:|---:|---:|---:|
| 1 | two-cycle | 2 ticks | .8815 | .8866 | .00782 |
| 2 | fixed point | 1 tick | .8104 | .8226 | — |
| 3 | two-cycle | 2 ticks | .8529 | .8608 | .01212 |

Initial fixed-point-only analysis did not converge for seeds 1 and 3, disproving the original fixed-point prediction. Lag checks showed two-step recurrence; the revised pass detected the cycles to <1e-10. Both two-tick products have spectral radius <1, supporting local attraction of those observed cycles; seed 2 is locally stable for one tick. Radii have different time horizons. Seed 1's internal point changes by .209 between phases and seed 3's by .363, while their output arrow differences are .00782 and .01212 respectively; readout largely cancels the oscillation at this particular port. This does not establish invisibility elsewhere, task impact, a globally stable system, or biological criticality.

The compiled inter-part graph has five cells, two edges, no strongly connected component with a cycle when delayed edges are included. Each cell has its own internal recurrence. The report does not include feedback through the host's flight physics, senses, cross-agent interactions or energy budgets. Its zero-input equilibrium/cycle search from one start can miss other attractors and periods above two. It reports no spectrum when neither a fixed point nor a two-cycle is found.

Checks: four unit tests cover known radii, non-normal transient amplification, delayed cycle detection, synthetic period-two behavior and an independent finite-difference Jacobian. Full-export finite-difference maximum discrepancies were 2.87e-11 / 1.65e-12 / 4.01e-11 across the three checkpoints. [Seed 1](../../volumes/results/fly_static_port_s1_20261211.json) · [seed 2](../../volumes/results/fly_static_port_s2_20261211.json) · [seed 3](../../volumes/results/fly_static_port_s3_20261211.json). Next analyze recorded operating states and a coupled closed loop; test local finite-time gain and noise recovery before relating any identified mode to selective mismatch sensitivity.

