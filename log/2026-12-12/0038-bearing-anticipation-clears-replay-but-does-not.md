## 2026-12-12 00:38 — Bearing anticipation clears replay but does not speed live fly rejoin

[Prediction and decision margins](0034-prediction-for-anticipating-two-fly-rejoin.md). Ran `python fly/pair_assembly/test_rejoin_bearing.py fly/pair_assembly/rejoin_bearing_20261212.json docs/fly/rejoin_bearing_20261212.json`. The two prior observations were 20 ms apart and the fixed lead was 40 ms. The current gap drove each frozen shelf reaction. The positive spring's marginal contribution through the existing radial clamp took the new bearing. Ideal range, bearing and observer yaw, the passive spring, range-rate damping, heading and altitude were supplied by the existing simulator and controller. No training or checkpoint selection.

| Fixed observations | Tracks | Present bearing MAE | Anticipated bearing MAE |
|---|---:|---:|---:|
| Crossing | 6 | 6.90° | 0.23° |
| Receding and drifting sideways | 6 | 2.01° | 0.35° |
| Moving, pooled | 12 | 4.46° | 0.29° |
| Stable peer with changing observer yaw | 6 | < 0.01° | < 0.01° |

Each track contributed 230 queries. Reflections paired the same motion and changing viewpoint, so 18 tracks represent nine scripted histories plus their mirrors. The moving-track gain was 93.5% and every moving track improved. Stable and mirror checks cleared the 0.01° tolerance. The lead preserved vector length to \(1.2\times 10^{-16}\) m. A fixed-input join check read identical gaps at the spring and preserved the scalar attraction under clamped and unclamped drive.

| Matched live metric | Present bearing | Anticipated bearing |
|---|---:|---:|
| Separated starts, median rejoin time | 423 ms | 423 ms |
| Gust cases with outward excursion | 0/6 | 0/6 |
| Original arena passes and safety passes | 12/12 each | 12/12 each |
| Timeouts | 0/12 | 0/12 |
| Largest undershoot below inner band edge | 0 mm | 0 mm |
| Closest 3D separation | 67.979 mm | 67.978 mm |

All six separated-start pairs tied individually at the arena's 0.5 ms sampling resolution (321–540 ms to begin the 100 ms hold). In the gust cases the spacing stayed inside the band, yielding one sample of delay from the impulse to the recorded start of the hold. The paired median gain was 0 ms against the prelogged 20 ms bar. The largest paired loss of minimum clearance was under 0.001 mm. The bodies did move differently, by up to 1.88 mm at recorded frames across all matched paths.

Keep present bearing on the shelf board. The bearing forecast improved on scripted constant-velocity geometry, while the probe showed no rejoin-time benefit in the tested live worlds. The gusts supply no evidence about recovery after a gust drives the pair out of band. The three seeds pair like-numbered flight and rejoin checkpoints at 1× and the first placement. The experiment leaves generalization across placements, densities and noisier bearings open. A next test at the steering link could first verify a lateral disturbance produces an actual out-of-band separation and measure the directional correction reaching the frozen flight board before comparing recovery again.

An independent run reproduced both new JSON files byte for byte. Running the previous rejoin bench reproduced its bench and recorded-path JSON byte for byte. The maximum Python-to-JavaScript port error was 0.00000815. A bearing fixture checked the past-only offset, signed reflection, the yaw transform and wraparound. A Node DOM fixture rendered 240 controller, case and time combinations across the three recorded-flight sections.

[All replay cases and aggregate scores](../../fly/pair_assembly/rejoin_bearing_20261212.json) · [All matched live paths and scores](../../docs/fly/rejoin_bearing_20261212.json) · [Flight replay](../../docs/fly/index.html#rejoin-bearing)
