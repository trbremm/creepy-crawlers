## 2026-12-10 23:09 — Held completion prevents repeats on the dynamic plant

[Fixed protocol](2308-pre-run-held-completion-on-a-dynamic-plant.md). Cloud command: `python volumes/dynamic_reflex_probe.py`. Used the existing descriptor for streaming paired histories. A hand-built completion bit and strain exposure count were in the outer controller. The commands changed the integrated spring mechanics in this run.

| Boundary | Completion, each arm | Repeated requests, rolling | Repeated requests, latched | Load stops, rolling / latched |
|---|---:|---:|---:|---:|
| Free | 72/72 | 72/72 | 0/72 | 0 / 0 |
| Distal clamp | 72/72 | 72/72 | 0/72 | 0 / 0 |
| Permanent jam | 0/72 | 0/72 | 0/72 | 72 / 72 |
| Jam released at tick 35 | 72/72 | 72/72 | 0/72 | 36 / 0 |

A repeat is a second drive bout under the same request. The latch eliminated repeats in all 216 completed requests and preserved completion in all 108 second requests to physically operable plants. A permanent jam never confirmed travel and stopped through the 48-sample load budget in all 72 requests per arm. The rolling arm hit the budget in another 36 requests after a released jam had already completed and the drive resumed. First free and clamped confirmations were ticks 19–24 and first released confirmations were ticks 46–52 in both arms. The fixed thresholds, boundary conditions and load budget are laboratory scaffolds. The completion bit remembers an observed threshold crossing, while the insulated history still carries the recent evidence used to find the crossing.

[Raw output](../../volumes/results/dynamic_reflex_20261210T220811358678Z.json), SHA-256 `785ce2d398a9a758f75acfb4e80ef53368cc02c02c80e1059ffe3a7f38fe8684`. Independently replayed all 288 closed-loop runs, compared streaming and batch execution of the same compiled history graph, verified all 24 old isolated plant traces still match, and ran the seven engine checks.
