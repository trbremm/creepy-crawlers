## 2026-12-10 21:57 — Beat-timed pending reflex recovers until relief arrives too late

[Fixed protocol](2156-pre-run-beat-timed-pending-action-in-the-exact.md). Cloud command: `/workspace/work/motor-venv/bin/python memory/reflex_beat_probe.py`. 480 runs, 48 conditions per arm (four delays, two plant availabilities, three pulse magnitudes, both signs). The pending gate alone permits one act when the plant works, but never retries on the initially blocked plant. The exact beat writes its phase on every attempt. Its action and relief traces matched the integer timer in all 48 conditions.

| Arm | Exactly one realized act at delay ≤6 | Recovered from initial block at delay ≤6 | Duplicate before first relief at delay 9 |
|---|---:|---:|---:|
| Ungated | 12/36 | 18/18 | 12/12 |
| Pending until relief, no timeout | 18/36 | 0/18 | 0/12 |
| Six-tick timer | 36/36 | 18/18 | 12/12 |
| Exact beat timer | 36/36 | 18/18 | 12/12 |
| Shelf beat (three relays × two offsets) | 214/216 | 108/108 | 72/72 |

Both exact timeout arms gave an opposite act in all 12 late-relief cases. With the shelf clocks, realized opposite acts also occurred in the same 72 late cases and in the two early duplicates caused by the s3 aligned condition. Those early duplicates happened at six-tick relief with a phase timeout after only five ticks. Shelf timeout ages ranged from five to eight ticks. A clock reports elapsed phase; it cannot tell whether an outstanding act failed or simply has a slow return. The next abstraction to isolate would be feedback that confirms a particular attempted act or reports availability independently of the absence deadline, while keeping the clock as a timing input.

[Raw data](../../memory/results/reflex_beat_20261210T205649073383Z.json), SHA-256 `46ad91bb93e964d56f7c9f4f2ab224922a48c84a94418e0219aa05df0041c978`. Checked 480 unique keys, all saved ungated traces for delays 1 and 3 against the prior run, exact-vs-integer equivalence, all wait-only blocked runs, and three exact shelf replays. The timing gate is hand built; the shelf beat still uses the frozen stock-density relay parts.
