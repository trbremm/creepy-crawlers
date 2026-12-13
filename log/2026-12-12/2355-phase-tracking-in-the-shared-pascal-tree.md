## 2026-12-12 23:55 — Phase tracking in the shared Pascal tree

[Predictions and follow-ups](2352-prediction-for-self-synchronization-in.md) and [replay with chart](../../fly/rhythm_handoff/locking/README.md). Geometric synchronization lead on fixed synthetic signals, using the same nonlinear Pascal tree and three twoway counter checkpoints. No flight or learned synchronization claim.

**Initial test.** The coupled pair kept joint spatial and temporal drift at .064 RMS versus .616 fixed and recovered a 30 degree jump in one cycle for all three streams. A 120 degree jump never recovered. A timing change by +120 degrees and one by -60 degrees accompanied by reversing both signed wants produce identical observations. Only the history or an external reference can distinguish those interpretations. Tracking each timing angle separately gave .067 RMS when only B drifted. Selecting by recent fit reached 98% choice in either pure regime but 49% with simultaneous drift.

**Three angles together.** On three fresh sequences with simultaneous drift, perpendicular corrections with velocity memory gave .071 RMS and 99.0% choice. Removing velocity gave .115 and 96.4%. The fixed receiver scored .628 and 68.2%. All three checkpoint results on all three streams passed .15 with velocity. Independent noisy observations gave .070. An initial joint-only control scaled the two time axes differently. Correcting that fixture changed only those joint rows. Continuous within-cycle drift on three further streams gave .071 RMS and 98.2% choice. The cost of velocity was slower recovery from a 30 degree jump, 11 to 14 cycles versus 4 to 7 without it. The large jump still failed.

**The swap.** Equal amplitudes leave only the difference between spatial and temporal phase visible. On seed 49062 the first distinct values after 40 equal cycles were .802 and .947. The first relay read .915 and .832. Over the next 88 cycles its RMS was .819 against the intended assignment and .077 when exchanged. Even a constant ratio of one half did not prevent swaps. Alternating the ratio between one and one half every cycle preserved identity on all 12 held-out streams in both starting orders. Grouping the same ratios in two blocks lost eight. Drift schedules were reused across independent draws.

**Stagger the updates.** The first 40 cycles copy one changing source to both channels. Delay one envelope from cycle 1, without moving the carriers. Restore independent undelayed wants for the same 88 scored cycles. Each row covers twelve matched sequences and all three counters. Pass means RMS below .15 in every counter.

| B delay in ticks | Passing streams | Swaps per counter | Choice after delay ends |
|---|---:|---:|---:|
| 0 | 4/12 | 8 | 33.5% |
| 1 | 4/12 | 8 | 33.4% |
| 2 | 8/12 | 4 | 66.3% |
| 4 | 12/12 | 0 | 98.3% |
| 8 | 12/12 | 0 | 98.4% |

Shifting both by four ticks left eight swaps. In the fresh transfer set, 3 to 8 ticks worked on 12/12 random-step streams whichever channel went first. Smoothing the source reduced that to 8/12 at four ticks and 10/12 at eight. Timing helps when it creates distinguishable variation. Next isolate whether a short burst of relative delay can restore a channel assignment already lost. No evidence here that a four-tick delay is universal or helps during the intervention itself.
