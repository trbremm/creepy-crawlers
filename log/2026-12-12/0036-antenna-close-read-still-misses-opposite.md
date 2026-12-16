## 2026-12-12 00:36 — Antenna close read still misses opposite recontacts

[Prediction and source provenance](0034-prediction-for-antenna-write-port-handoff.md) · [Replay](../../library/commit_ring_probe.py) · [Raw per-bout scores and sample traces](../../library/results/antscan/commit_ring_handoff_20261212.json)

Ran `python library/commit_ring_probe.py library/results/antscan/commit_ring_handoff_20261212.json` with Python's Torch 2.6.0+cu124 on CPU, NumPy 2.5.4 and the probe's default density settings. This was fixed-input replay at the commit field port. One shelf checkpoint (`bit_ring_b4_s2`), 32 fresh pairs, four poses and three placement IDs per density. The three IDs at 1× have identical geometry. The pose transformations also share histories. The counts below use only the straight pose, and the other poses produced identical scores. The side flicker here was a deterministic alternating sign after each onset with random magnitudes. Held strength varied below the release threshold in the gaps and above it during the bouts.

| Arm, 1×–3× | First bouts correct continuously from tick 5 | Opposite bouts correct continuously from tick 5 | Opposite wrong-sign ticks in the raw read | Opposite wrong-sign ticks emitted |
|---|---:|---:|---:|---:|
| Adjacent read on ticks 5–6, mean from tick 7 | 288/288 | 0/288 | 576 | 0 |
| Unchanged mean ring | 288/288 | 0/288 | 1,149 | 0 |
| Fresh direction | 0/288 | 0/288 | 4,725 | 4,725 |
| Exact latch with matched blanking | 288/288 | 288/288 | 0 | 0 |

Both ring arms were silent at elapsed ticks 5 and 6 on every opposite recontact at 1×–3×. Both remained correct from tick 7, 40 ms late, including the 1- and 2-tick gaps. On the stored 1× example with a one-tick release, the adjacent read reached +.010 and +.040 at ticks 5 and 6 in the new direction, while the mean reached +.065 and +.221. The required threshold was +.25. At tick 7 the full mean reached +.404. Here the nearby read shed the old sign earlier, but the new sign grew more slowly than in the full mean.

At ½× the adjacent handoff held from tick 5 in 64/96 first bouts, versus 96/96 for the unchanged ring. Both passed 0/96 opposite bouts and became continuously correct at ticks 7–9. The handoff emitted 22 stale ticks across these opposite bouts, all during ticks 5–6. The mean emitted zero. This reveals a failure that counting deadline misses alone would miss.

All four arms released immediately when held strength dropped below .04. One seam and physical side swap negated the output, and two seams restored it, with zero measured error. The hold and overwrite result rejects this fixed adjacent-mean handoff. The live gate stayed closed, so there are no new arena days or behavioral claims. Keep the handwritten onset latch in the deployed board.

The next discriminating port experiment is a separate fast memory for the onset sign with its own local state, paired with the held ring. It must carry the new sign once the two-tick writer goes quiet and stay safe through short-gap recontacts before the ring is read. An exact fast onset latch provides the timing control. The previous fast/gated result used a different read schedule, so it leaves this deadline open. Retire the timed selector only after a fixed local read or circuit-driven handoff passes the same gate.
