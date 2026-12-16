## 2026-12-11 17:04 — BOLT arrival probe resolves traction before command issue


The [pre-run prediction](1702-prediction-for-a-bolt-command-arrival-traction.md) passed the diagnostic test in 3/3 seeds and missed the decision test in 3/3. In 576 held-out paired cases the pulse chose the correct traction hypothesis 576 times, holding the approach power chose it 572 times, and freezing the pre-probe weights chose it 523 times.

### What the decision center could know

Two straight-line forward models share the stationary start, command history, delay, and the time when grip might change. One assumes firm grip after that time, the other low grip. The local port compares their predictions to the forward encoder and accelerometer readings at acquisition time, accumulating a likelihood ratio with fixed residual scales (0.025 m/s and 0.35 m/s²). Its confidence is the larger model weight. This is a coded reference with a restricted two-hypothesis prior, uncalibrated on hardware. The real simulated grip varies by up to 10% around each model value.

The active arm issues six reverse ticks and six forward ticks while the hold arm keeps the approach command. Both then issue the approach command until the common decision time. At that time the latest motion sample used was already two or three ticks old. Both candidate states are projected through the pending queue to the instant just before the new command is applied (40 or 120 ms later). The chooser sees predicted endpoint errors for five follow-up powers. True arrival velocity and terminal position enter scoring only. The blind arm repeats the physical pulse and forecasts through the identical queue with its model weights frozen before the pulse. Each blind/active pair reached exactly the same true arrival speed.

### Held-out results

Each seed had 48 fresh routes crossed with two floors and two command delays. Twelve routes per seed had an encoder outage during the diagnostic window. The common-prefix noise seed, approach, clock and physical parameters were paired by route. Case counts include repeated conditions of a route.

| Policy | Mean arrival speed error (mm/s) | Mean endpoint miss (mm) | Motor effort (full-power s) |
|---|---:|---:|---:|
| Hold approach | 4.08 | 154.51 | 0.1742 |
| Probe, use new evidence | 1.17 | 178.41 | 0.1599 |
| Same probe, freeze evidence | 6.28 | 178.55 | 0.1728 |
| Choose by range | 3.05 | 144.91 | 0.1682 |
| Choose by range and local confidence | 3.69 | 146.93 | 0.1676 |
| Shuffle confidence within range and delay | 3.58 | 151.63 | 0.1723 |

The active candidates differed by 35.19 mm/s on average at arrival. The pulse improved speed accuracy versus both diagnostic controls in every seed and at each tested delay, including the encoder-outage subset. The evidence changed follow-up motor power in 80/576 comparisons with the blind pulse, reducing average endpoint error by only 0.14 mm. The probe itself cost 23.90 mm of mean endpoint accuracy relative to holding. No arm hit a wall.

All three selection sets produced the same policy: the range-only chooser probed near the goal; the confidence chooser probed only when near and already confident. The latter probed 84 times against 179 for range only. It beat shuffled confidence in every seed, but added 0.11, 2.81 and 3.15 mm of endpoint error versus range only. Range and timing already provided most of the actionable information for this single straight-line choice. There is evidence that local confidence carries information, and insufficient task benefit to give it control over this probe.

The next discriminating test would give the decision center both candidates' preferred actions and their predicted cost of a wrong choice. A cautious policy can then spend a probe when model disagreement changes braking versus driving. This would require new selection and held-out routes. These results cover a reference observer and discrete controller in a known two-floor simulator; the frozen learned navigator and hardware were outside this test.

Run `node sphero/check-arrival-probe.mjs` to print the seed results, or supply a fresh JSON path to retain all paired rows. [Bench](../../sphero/check-arrival-probe.mjs) · [Archived selection and held-out rows](../../sphero/results/bolt-arrival-probe-2026-12-11.json.gz)
