## 2026-12-11 09:06 — A phase-marked seam confirms fresh writes with matched paths


[Fixed protocol](0905-pre-run-receiving-seam-with-a-phase-marked-write.md). Ran `/workspace/work/motor-venv/bin/python volumes/phase_write_probe.py`. The [raw 120 runs](../../volumes/results/phase_write_20261211T080620173890Z.json) contain three mouth seeds, two loads, four transport fixtures and five policies. The phase reader receives the differential mode of a two-rail port. It remembers the last confirmed polarity. The implementation uses common/differential modal updates for the paired rails, with the original scalar update preserved in the common mode. The simulator still supplies values and their transport delay at the transmitter. Only the reference receiving arm reads back the modeled write event to open the outlet.

| Nominal fixture | Ungated live delivered / wrong | Direct receiving reference | Phase carrier | Phase drain delivered / wrong |
| --- | ---: | ---: | ---: | ---: |
| On time | 216 / 0 | 216 / 0 | 216 / 0 | 216 / 0 |
| Two-tick skew | 216 / 2 | 205 / 0 | 205 / 0 | 216 / 0 |
| Varying skew, adjacent repeats | 216 / 5 | 207 / 0 | 207 / 0 | 216 / 0 |
| Intentionally split paths | 216 / 5 | 207 / 0 | 198 / 0 | 216 / 0 |

Matched phase met all fixed criteria. Across matched nominal and pressure fixtures, 1081/1085 confirmations occurred on the write tick and 4/1085 one tick later. None arrived earlier. All 108 second copies of adjacent repeated values confirmed in the matched nominal repeated stream (108 of 108 pairs). The silent arm acknowledged none in all 24 worlds and preserved all waiting payloads. In the exact seed 47 replay, the uncontrolled dial again misrouted IDs 19 and 55 on ticks 117 and 331. The phase arm confirmed each at contact age two and later delivered both to the lower outlet. The matched phase and reference had the same counts at nominal load. Pressure exposed the throughput cost of a one-payload neck and four-tick dwell. Under varying skew both delivered only 100/216 by cutoff and 124/216 after drain.

The bypass that fired the marker at admission reproduced the two original wrong exits and the five wrong exits in the varying-skew nominal stream. Deliberately splitting marker and scalar paths produced 82 early confirmations at nominal load and 47 under pressure, even though no wrong outlet happened in these split fixtures. This is a dependency on paired transport, not evidence that the marker can correct path mismatch by itself. A future physical implementation needs a paired socket or carrier whose common and differential modes stay coupled, and a recovery rule for a missing phase if blocking indefinitely is unacceptable.

Verification: [the rerun](../../volumes/results/phase_write_20261211T080702683830Z.json) reproduced the raw export byte for byte. All seven exact engine checks passed.
