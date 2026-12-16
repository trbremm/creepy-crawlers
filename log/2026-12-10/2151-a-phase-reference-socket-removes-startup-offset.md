## 2026-12-10 21:51 — A phase-reference socket removes startup offset

[Fixed protocol](2150-pre-run-stacked-sockets-for-a-beat-phase.md). Cloud command: `/workspace/work/motor-venv/bin/python memory/beat_socket_probe.py`. Two exact clock arms, 216 shelf-swap cases. Unlike the preceding beat bench, this one reads the full anti-periodic half cycle, including the join. Keep comparisons within this run.

Both exact signed delay rings gave the 84-tick beat. A two-tick start offset caused 0.89760 rad of error against the unwritten reference. The phase-reference stack removed that error: its aligned and offset stored traces agreed at serialized precision, and the maximum nominal error was 2.32e−15 rad. The concentration-like gate and one-shot hard write agreed exactly on the write decision and all samples in every arm. This establishes that the gate can time the write; it has no demonstrated advantage over hard gating in this setup.

| Density | Shelf A only | Shelf B only | Both shelf |
|---|---:|---:|---:|
| ½× | 4/18 | 0/18 | 0/18 |
| 1× | 12/18 | 6/18 | 15/18 |
| 2× | 6/18 | 2/18 | 6/18 |
| 3× | 10/18 | 10/18 | 10/18 |

At 1×, both-shelf passed 9/9 aligned and 6/9 offset cases. In the offset arm, writing the reference reduced median nominal circular MAE from 0.89009 to 0.34260 rad (roughly 11.90 to 4.58 ticks over an 84-tick phase). Using the separately calibrated rate, residual median MAE for that group was 0.04765 rad, so much of the remaining error against the nominal clock was frequency error. A single shelf substitution sometimes performed worse than two shelf substitutions; frequency errors can partially cancel in a relative read. Of all shelf-swap cases, 22/216 did not write because at least one phase amplitude fell below the guard at the scheduled mark.

[Raw results](../../memory/results/beat_socket_20261210T205044820177Z.json), SHA-256 `43efca20657df8668c45e5f5fafad8f7f4aa1aeb34e6b19baefa41bd3c0b7904`. Verified unique keys, exact ideal control, and three exact shelf replays. The memory page compares the stored phase of the exact stack with a matched shelf pair. The write fixes a phase origin while leaving oscillator frequencies to the delay paths.
