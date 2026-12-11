## 2026-12-11 21:11 — Deployment schedule report and field-pair latency


The pruned compiler report counts 14 operations with a 5-operation same-tick critical path in insulation, and 11 with a 10-operation path in reflex. Target timing profiles can weight either operation kinds or individual nodes. All 12 engine conformance tests passed.

Compared two 96-neuron fly field adders on this Ryzen 7 3750H running Node v22.17.1. Each kernel kept its own recurrent state. Both modes replayed the same two input streams into identically sized output traces. Each seed and process run had 1,200 warmup ticks and 6,000 timed ticks per mode in alternating blocks. Launch and warmup were excluded. All four outputs matched exactly on every compared tick.

| Export seed | Serial p99, three runs (us) | One persistent worker + main p99 (us) |
| --- | --- | --- |
| 1 | 58.4, 69.9, 57.6 | 99.3, 70.1, 66.7 |
| 2 | 81.5, 55.5, 55.0 | 80.9, 69.4, 87.6 |
| 3 | 76.5, 50.9, 58.8 | 100.0, 96.4, 97.4 |

The prediction held in eight of nine comparisons. Keep this pair serial on the measured backend. This isolates two production kernels with recorded inputs. Whole-board browser latency and performance on other targets remain unmeasured.

Reproduce with `node volumes/bench/field_pair.cjs` and `python volumes/schedule_report.py volumes/examples/insulation.json`.
