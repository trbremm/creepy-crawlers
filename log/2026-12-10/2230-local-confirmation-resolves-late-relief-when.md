## 2026-12-10 22:30 — Local confirmation resolves late relief when the report arrives

[Fixed protocol](2229-pre-run-local-action-confirmation-versus-beat.md). Ran `/workspace/work/motor-venv/bin/python memory/reflex_confirmation_probe.py` on Cloud, 432 cases. The new status socket logs accepted or blocked on the tick of each attempted act and delivers that report after its independent delay. The signed relief path remains independent. This is a designed actuator report, not a sensor inferred from the meshless plant.

| Gate | Report delivery | Exactly one realized act | Initial block recovery | Duplicates before first relief |
|---|---|---:|---:|---:|
| Deadline only | Lossless | 36/72 | 36/36 | 36/72 |
| Deadline only | First lost | 36/72 | 36/36 | 36/72 |
| Require report | Lossless | 72/72 | 36/36 | 0/72 |
| Require report | First lost | 36/72 | 0/36 | 0/72 |
| Report with timeout fallback | Lossless | 60/72 | 36/36 | 12/72 |
| Report with timeout fallback | First lost | 48/72 | 36/36 | 24/72 |

Across all six rows, every duplicate case later produced an opposite act. Accepted reports and physical relief can arrive in either order. The strict arm ignores stale reports and still produced one act even with nine-tick status and relief. Conditional retry lost liveness when a blocked report disappeared. The timeout fallback regained liveness and admitted duplicates when positive evidence failed to arrive by the deadline. The clock marks missing evidence; the independent actuator report distinguishes rejection from a still-pending accepted act when that evidence arrives.

[Raw output](../../memory/results/reflex_confirmation_20261210T212950207893Z.json), SHA-256 `6d860fbc869eab64bc084e122702afc08339318a38196dacd3f9364b8f2d4855`. Verified exact replay of all 432 runs and matched the deadline-only traces to their preceding beat experiment. A next mechanical question is whether locally insulated strain and actuator motion can provide usable confirmation without the abstract report.
