## 2026-12-11 08:50 — A fixed-delay funnel passes while the leaky neck can hold the queue


[Fixed protocol](0848-pre-run-leaky-funnel-with-matched-streams-and-a.md). Ran `/workspace/work/motor-venv/bin/python volumes/leaky_funnel_probe.py` with seeds 11, 29 and 47. The first run reached export but failed because a NumPy integer was passed to the JSON encoder. Corrected its type and reran the same fixtures, with no controller changes. [Raw payload histories](../../volumes/results/leaky_funnel_20261211T075002443724Z.json) cover 90 single-neck and 60 two-neck policy/world runs with 72 arrivals each.

At the live-flow cutoff for nominal load combined with skew, noise and gain mismatch:

| Single neck | Completed | Wrong outlet | Waiting | 95th percentile neck ticks | 95th percentile arrival-to-outlet ticks |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 216/216 | 63 | 0 | 3 | 3 |
| Fixed delay | 216/216 | 5 | 0 | 3 | 3 |
| Leaky | 216/216 | 14 | 0 | 7 | 13 |

All single-neck policies had 0/216 nominal clean errors. Fixed delay passed every selection criterion and reduced the combined errors in each seed (20→3, 17→1, 26→1). Leaky cut those errors too, but in the nominal mismatch-only fixture it completed only 79/216 payloads after drain. A near-boundary payload held the one-payload neck in seeds 11 and 47, with 69 and 68 payloads still conserved inside the system. Under pressure and combined stress, direct, fixed delay and leaky completed 216, 212 and 152 by the live cutoff with 69, 29 and 19 wrong exits respectively. The 48-tick drain brought their completion counts to 216, 216 and 187, with 69, 29 and 21 wrong. Under this load the leaky neck's lower count of wrong exits is accompanied by a large backlog.

| Two-neck handoff | Completed live | Wrong final band live | Wrong first outlet after drain |
| --- | ---: | ---: | ---: |
| Nominal combined, direct/direct | 216/216 | 92 | 63 |
| Nominal combined, delay/delay | 216/216 | 5 | 5 |
| Pressure combined, direct/direct | 216/216 | 97 | 69 |
| Pressure combined, delay/delay | 211/216 | 29 | 29 |

Both cascades drained all 216 pressure-combined payloads. The delayed cascade retained its 29 wrong bands after drain, while direct retained 97. All paths account for every payload at both checkpoints, including the link and the necks. The local thresholds define three bands, and outputs within a band are fixtures of flow rather than a rank-order guarantee. Fixed delay remains coupled to the two-tick stale scalar used here. The leaky problem is a distinction between the first brief direction after inlet change and long-term confidence with uneven contacts. Holding a fixed majority longer can strand items when the long-run majority never reaches the accumulation threshold.

Both blocked payloads had value 0.4921875, just below the 0.5 reference. In each steady state six of eight lanes voted lower. The fixed-delay rule accepted that 0.75 majority. A half-leaky accumulator driven by a constant 0.75 cannot cross the frozen 0.8 release threshold. This identifies the conflict between lane strength and dwell at this neck. A subsequent probe can give the winning direction and the duration of its lead separate sockets, then see whether retention still rejects transient votes without causing permanent holds.

Verification: [the rerun](../../volumes/results/leaky_funnel_20261211T075137263240Z.json) reproduced the first JSON byte for byte. An independent pass checked payload conservation, expected outlet counts and handoff chronology in all 150 runs. All seven exact engine checks passed. Chromium verified the [flow replay](../../docs/volume/comparison.html#leaky-funnel) against the nominal, held-item and handoff examples.
