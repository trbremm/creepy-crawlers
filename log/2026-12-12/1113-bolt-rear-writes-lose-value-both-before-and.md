## 2026-12-12 11:13 — BOLT rear writes lose value both before and after the turn


Ran `node sphero/check-context-recall.mjs sphero/results/bolt-context-timing-20261212.json.gz --timing` on new fixtures from seed 741253. This used 64 front and 64 rear encounters per school, each sector comprising 32 physical mirror pairs. See the [prediction](1112-prediction-for-separating-bolt-rear-turning.md).

| School | Rear held satisfaction / misses | Only before turn | Only after turn | Erased |
|---|---|---|---|---|
| 11 | .0037 / 17 | .0075 / 16 | .0047 / 15 | .0109 / 13 |
| 23 | .0042 / 17 | .0081 / 16 | .0053 / 15 | .0118 / 13 |
| 47 | .0040 / 13 | .0061 / 16 | .0053 / 10 | .0113 / 13 |

Either timing restriction outscored full rear recall in all three schools, and neither recovered the erased-write satisfaction score in any school. Seed 47 had three fewer misses with recall only after turning while its mean time rose from 4.72 s to 5.40 s (misses counted as 8 s). The same paired score shows why a hit count alone would have led to a different decision.

The front-only reference reached all 192 front targets. It took 2.22–2.32 s compared with 3.40 s after erasure, with mean satisfaction .0381–.0393 versus .0151–.0162. It reproduced erased rear trajectories exactly. This is a useful diagnostic baseline for a new school. Before training another address or latch, perturb the longitudinal write at a known rear turn phase and check for a sign and amplitude that beats zero. If the explored writes cannot help in a reachable phase, the motor consumer needs a different port. If a repeatable useful window exists, compare a phase-local eligibility trace with the original trace under the current center-target satisfaction readout.

[Raw timing scores](../../sphero/results/bolt-context-timing-20261212.json.gz) · [Probe](../../sphero/check-context-recall.mjs).
