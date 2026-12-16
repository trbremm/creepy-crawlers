## 2026-12-10 21:41 — Ring wiring survives embedding and proximity changes timing

[Fixed protocol](2140-pre-run-intrinsic-ring-versus-proximity.md). Ran `python volumes/ring_geometry_probe.py` on Cloud. Thirty matched configurations, every site pulsed separately. Intrinsic traces were identical across all five placements at each size. A rigid tilt from 2D into 3D preserved the proximity graph and full traces for both the circle and the fold.

| Sites | Intrinsic opposite-site delay | Flat fold with proximity | Flat-fold shortcuts | Separated 3D fold delay | Remaining shortcuts |
|---|---:|---:|---:|---:|---:|
| 8 | 4 | 1–3 | 8 | 3 | 2 |
| 12 | 6 | 1–5 | 14 | 5 | 2 |
| 16 | 8 | 1–7 | 20 | 7 | 2 |

The spectral radius and uniform-mode gain remained 9/8 in every case. The normalization constrains uniform growth, while ambient shortcuts change propagation. Lifting the interior of one folded row removed most shortcut edges. The two retained proximity edges near the endpoints still saved one tick. The bench establishes an embedding-versus-wiring distinction for this linear ring. It does not choose an ideal dimension for a learned volume.

[Raw graph and traces](../../volumes/results/ring_geometry_20261210T204049070260Z.json). Pulse arrival matched independently computed shortest-path lengths in all cases. Shape, adjacency, full opposite-site trace, and spectral radius are recorded.
