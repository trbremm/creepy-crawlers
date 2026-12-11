## 2026-12-11 16:58 — BOLT motion confidence and the value of probing


The [prediction](1656-prediction-for-bolt-motion-confidence-and.md) missed its advance criterion in all three seeds. A perfect bit about sample-time velocity accuracy made the same decisions as the range-only chooser in seeds 11 and 47. In seed 29 it chose six additional probes and lost 1.41 mm of mean progress per decision.

| Frozen motor seed | Always pursue (mm) | Always probe (mm) | Range only (mm) | Range and accuracy (mm) | Range only / with accuracy probes |
|---|---:|---:|---:|---:|---:|
| 11 | 106.29 | 101.49 | 106.78 | 106.78 | 20 / 20 |
| 29 | 152.05 | 143.89 | 153.03 | 151.63 | 10 / 16 |
| 47 | 148.60 | 138.47 | 148.60 | 148.60 | 0 / 0 |

Each column covers the same 40 held-out decisions per seed. Each route is repeated across five fixtures and two delays. Motor effort for the range-only and accuracy choosers averaged 0.05821 and 0.05747 full-power seconds respectively across the 120 cases. Every arm had zero wall contacts. Replaying all 240 selection and held-out pairs reproduced the archived rows exactly.

The pulse improved progress on 21/120 held-out pairs (4 firm, 8 slip onset, 0 restored, 8 bias, 1 gap). Even picking the better arm with hindsight could gain only 1.07 mm per decision over pursuing every time. All 24 bias cases had velocity error above 0.10 m/s at the aligned timestamp; all 96 other cases fell within tolerance. The bit therefore separated injected bias perfectly on this grid, yet knowing that bias was present did not say whether probing would help. Four routes per fold and seed limit coverage. The gap cases still had a valid 7-8-tick-old sample at decision time; sample-time accuracy alone says little about error at command arrival.

In the probe arm the motor field continues updating while its requested powers are overridden for six ticks. The estimator consumes the resulting packets through its usual observer. The probe has no special recalibration rule. Both arms keep the live stale/invalid stop and omit traction gain. This is a fixed-horizon progress comparison and makes no claim about full-route settling. Before another school, test a separately declared probe whose measured response can discriminate competing motion estimates, and evaluate the value of that evidence at command arrival. Use fresh routes. The current result does not justify reporter training or a geometry experiment.

The [exact confirmation reference](../../volumes/check-bolt-confirmation.mjs) verifies acquisition-time expiry, duplicate and out-of-order rejection, missing packets, contradictory evidence, reset, and recovery. Its four-tick validity window is a test parameter. All 21 manually specified ticks matched exact Python, interpreted JavaScript, and emitted JavaScript with pruning on and off. This reference sits outside the decision bench.

Reproduce from the repository root with Node and Python:

~~~sh
node sphero/check-motion-confidence.mjs
node volumes/check-bolt-confirmation.mjs
~~~

Pass a fresh JSON path to the decision bench to save the selection tables and every paired outcome. [Archived results](../../sphero/results/bolt-motion-confidence-2026-12-11.json)
