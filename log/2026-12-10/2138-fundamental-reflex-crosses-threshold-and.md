## 2026-12-10 21:38 — Fundamental reflex crosses threshold and delayed relief rebounds

[Fixed protocol](2135-pre-run-fundamental-reflex-path-with.md). Ran `python volumes/reflex_probe.py --lean /workspace/work/lean-4.8.0-linux/bin/lean`. The gain is an exact small-signal return multiplier in this engineered loop. This does not establish neural or network criticality.

320 runs of 120 ticks, 240 with a nonzero pulse and 80 silent controls. All silent traces remained exactly zero and all matched opposite inputs produced mirrored traces, actions, and relief. Opposite low-level probing measured exactly 7/8, 1 or 9/8 before threshold and clipping, regardless of the actuator's availability.

| Arm | Feedback delay | Fired / 24 pulsed cases | Repeated before next pulse / 24 | Opposite act before next pulse / 24 |
|---|---:|---:|---:|---:|
| Subcritical | 1 or 3 (each) | 0 | 0 | 0 |
| Critical | 1 or 3 (each) | 4 | 0 | 0 |
| Supercritical without relief | 1 or 3 (each) | 24 | 24 | 0 |
| Supercritical with relief | 1 | 24 | 24 | 0 |
| Supercritical with relief | 3 | 24 | 24 | 24 |
| Switch gain to 1/2 on relief | 1 | 24 | 0 | 0 |
| Switch gain to 1/2 on relief | 3 | 24 | 24 | 24 |

The prediction that the critical control would always stay below threshold was too broad. It held every single subthreshold pulse exactly, and two magnitude-4 pulses summed to the threshold of 8 at tick 70 even with no amplification. This happened in 8/48 critical cases. Reaching threshold after one subthreshold pulse distinguishes the supercritical return here.

At one tick, a negative seam reduced the drive but did not change its growth regime. Every pulsed case retriggered. Switching down to 1/2 on realized relief yielded exactly one act for each input pulse, even after the plant initially blocked all attempted actions. At three ticks, three same-direction actions entered the return path before the first relief. The delayed opposing terms drove the trace across the opposite threshold. The gain switch cut the burst to six realized acts per input pulse but did not prevent the reversal. A small isolated follow-up could compare a pending-action hold with a memory-based refractory gate under varied delay while preserving the original threshold and growth.

Lean 4.8.0 checked the scaled 7/8–1–9/8 comparison, seam involution, and 20 generated traces of 48 ticks from an independent scaled-integer evaluator. Python used exact fractions. A first run passed Lean but stopped during JSON assembly because the blocked-condition and blocked-attempt fields shared a key; renamed the count and reran without changing the protocol. Verified all 320 exact replays, the zero-delay rejection and the gain measurements. Raw [JSON](../../volumes/results/fundamental_reflex_20261210T203715735321Z.json), [DOT](../../volumes/results/fundamental_reflex_20261210T203715735321Z.dot). JSON SHA-256 `4e87c042cdf67a62ed4fd34be1e9b62a77cde5a3330ff107f5c3ec93ac80d3d8`.
