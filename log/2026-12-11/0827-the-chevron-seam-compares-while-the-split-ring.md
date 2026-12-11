## 2026-12-11 08:27 — The chevron seam compares while the split ring filters


[Fixed protocol](0825-pre-run-chevron-seam-and-split-tip-ring.md). Ran `/workspace/work/motor-venv/bin/python volumes/chevron_probe.py` with NumPy 2.3.5. The probe reuses the school inputs and builds a single continuous local graph, with no mirrored execution, fit, or reset between the two intervals in the streaming exam. The physical inputs are signed drives, so this is a test of where to put the operations, with a designed inhibitory subtraction and rectification at each facing contact. It is not a trained or shelf-compatible implementation. Three placement seeds (11, 29, 47) at four densities gave 12 matched worlds. Readout counts below are at tick 24.

| Arrangement | Clean quarter-grid | Clean fine | Wider common drive | Noisy fine | Arm gain mismatch | Changed input |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shared seam + closed rings | 3468/3468 | 1020/1020 | 240/240 | 1010/1020 | 870/1020 | 1224/1224 |
| Shared seam + open arcs | 3468/3468 | 1020/1020 | 240/240 | 999/1020 | 858/1020 | 1224/1224 |
| Shared seam + direct sockets | 3468/3468 | 1020/1020 | 240/240 | 984/1020 | 840/1020 | 1224/1224 |
| Arms beyond seam reach + closed rings | 1836/3468 | 132/1020 | 24/240 | 132/1020 | 132/1020 | 240/1224 |
| Parallel arms with same seam and rings | 3468/3468 | 1020/1020 | 240/240 | 1010/1020 | 870/1020 | 1224/1224 |

Straightening the arms while preserving their contacts gave identical traces for every case. Swapping the clean inputs swapped the two traces exactly. With intact contacts, all three collectors settled on clean late changes at ticks 19–21, median 19, with zero correct at tick 12 and every late tie (408/408) quiet by tick 24. Clean fine comparisons from a fresh state all settled by tick 6. The bench uses a fixed local activity threshold. A quiet tie here is known from the injected inputs and gives no affirmative equality signal.

Closure reduced noisy errors from 36 (direct) and 21 (open) to 10 (ring). Every noisy error in all three came from activity on a tie. Closure met the 25% reduction against both controls in **8/12** worlds, short of the **9/12** bar. One open-versus-closed zero-error tie does not count towards a reduction. Under fixed ±1% arm gain error, just 74/204 ties were quiet for the ring, and 34/1020 comparisons lit both outputs. A local gain-balance test would target the demonstrated failure: equal input at the ports need not produce equal drive at the seam. The historical strict shelf readout used its own clouds, 12 ticks, and post-readout noise. Its scores are context rather than a matched head-to-head.

[Raw per-world results](../../volumes/results/chevron_20261211T072703733694Z.json) record operand pairs, prior inputs, contact matrices, jittered 3-D placements, collector connections, gain draws, per-case settled ticks and levels at ticks 12 and 24. Independent contact noise is seeded by world and shared across topology arms. The [site replay](../../docs/volume/comparison.html#chevron) steps through recorded traces from one full-density world, including a late tie, a fine reversal, noise, and fixed mismatch.

Verification: a [second run](../../volumes/results/chevron_20261211T072843205957Z.json) reproduced the first JSON byte for byte. It reuses the same seeds and adds no independent worlds. All seven exact engine checks passed. Headless Chromium replayed the late tie through tick 24, selected a fine A lead and then disconnected the seam, and switched to the noisy-input recording.
