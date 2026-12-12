## 2026-12-11 08:34 — T equality stem catches reversals and misses delayed arrivals


[Fixed protocol](0833-pre-run-t-volume-with-an-input-present-equality.md). Ran `/workspace/work/motor-venv/bin/python volumes/t_equality_probe.py` on 12 seed-density worlds. An initial run stopped before recording because the input array was missing its stage dimension. Fixed that shape error and ran the frozen protocol. [Raw traces and fixtures](../../volumes/results/t_equality_20261211T073420388031Z.json).

Before follow-up: the 24-tick staggered-arrival exam ends with 168/408 ties active for the leaky and delay stems versus 408/408 for direct. Extend only the observation window to 48 ticks for those same fixtures, with frozen circuits, to distinguish a deadline miss from lasting silence. Since the cases begin vacant, a longer zero prehistory changes no stored state in the presence-gated arms. Check that their first 24 samples are identical to the primary run. Predict all will settle by 48. Keep the 24-tick deadline failure in the primary report.

| Fixture | Direct | Leaky | Delay only |
| --- | ---: | ---: | ---: |
| Unequal reversals with any false pulse | 432/648 | 0/648 | 432/648 |
| Clean held ties active at tick 24 | 204/204 | 204/204 | 204/204 |
| Changed-to ties active at tick 24 | 408/408 | 408/408 | 408/408 |
| Missing inputs quiet throughout | 612/612 | 612/612 | 612/612 |
| Staggered ties active at tick 24 | 408/408 | 168/408 | 168/408 |
| Noisy held ties active at tick 24 | 87/204 | 86/204 | 90/204 |
| Held ties active with arm gain mismatch at tick 24 | 26/204 | 26/204 | 26/204 |

The direct stem's false pulses all lasted one tick. Delay moved them two ticks later. Leaky accumulation removed them and added two ticks to the onset of a simultaneous changed-to tie (11 versus 9). All 816 clean held unequal queries stayed quiet with presence gating. All 612 drops from a held tie cleared in 4–5 ticks on the leaky stem. Without presence gating all 612 absent or partial-input cases pulsed, and 228 were still incorrectly active at tick 24. The bent crossbar reproduced the leaky traces exactly.

[Extended raw staggered traces](../../volumes/results/t_equality_staggered_20261211T073451336739Z.json) reproduce the first 24 samples of every presence-gated arm exactly. All 408 ties were recognized by tick 26 on leaky and delay, versus tick 24 on direct. The first 24-tick deadline remains a miss. This isolates a timing tradeoff from the more substantial failures on noisy and gain-shifted ties. With the fixed parameters, leaky integration is useful for filtering momentary agreement, while the mean junction admission depends strongly on balanced and aligned input paths. The local presence carrier is an input contract in this prototype, including when a legitimate value is zero.

[Recorded browser replay](../../docs/volume/comparison.html#t-equality) includes a reversal with a one-tick pulse, a real tie, missing inputs, input loss and a staggered tie that reaches the leaky stem at tick 26.

Verification: rerunning the T probe and the chevron probe after extracting the shared opposed socket reproduced both original files byte for byte. All seven exact engine checks passed. Chromium verified the reversal, missing-input and staggered-arrival controls against the recorded data.
