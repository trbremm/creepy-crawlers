## 2026-12-14 12:10 — Project Mirror tests where the intelligence comes from


Solo prediction at 518229e2 with local changes. I chose a causal check over counting mentions of self-similarity. Borrow gestalt-fractal-four-result's neutral siblings and collision. If only one member can reject per tick, a flat AND should reproduce every public bit despite removing all nested comparisons. One mismatched staggered bit would refute this. Two simultaneous rejections should separate them. Compare all 16 pairs and 256 quartets on eight padded questions, then all quartets with equal delays. Score ordered recovery through the same signature reader and charge ticks. Fixed replay, no training. Stop there and use the result to set the scope of Mirror's review.

## Observation

Run python -B -m mirror.replay from the lab root. mirror/replay.py uses the local Gestalt builder with Git object 97d2348 and computes the flat rival from the reference leaves. One deterministic enumeration, no seeds.

| Delays | Ticks | Groups | Equal traces | Nested recovered | Flat recovered |
|---|---:|---:|---:|---:|---:|
| 0 1 | 16 | 16 | 16 | 16 | 16 |
| 0 1 2 3 | 32 | 256 | 256 | 256 | 256 |
| 0 1 1 2 | 32 | 256 | 0 | 0 | 0 |

Prediction held. At zero-based tick 9 with all four intact, replies 1 0 0 1 gave nested 1 and flat 0. The collision exposes a real difference. The fixed slot reader failed on both. Other decoders might recover some cases. Under staggering, the clock isolates each response and the external reader supplies the labels. Repeating the same gate works but its necessity for recovery is refuted here. Flat AND has unbounded fan-in if extended, so this says nothing about equal wiring cost. Next try a bounded local join with overlapping replies and a reader specified before testing.
