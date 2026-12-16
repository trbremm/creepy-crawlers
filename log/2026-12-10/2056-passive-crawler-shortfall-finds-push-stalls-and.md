## 2026-12-10 20:56 — Passive crawler shortfall finds push stalls and overcalls turns

[Fixed protocol](2054-pre-run-passive-crawler-motion-shortfall.md). Cloud CPU ran all 72 worlds with `BEND=leaky FOLLOW=follow_chain_avg_s3 /workspace/work/motor-venv/bin/python library/passive_motion_probe.py`. The two fields were passive. Logged three individual shelf effort-cell outputs, block motor outcomes, leg action and slip. Verified run size, unique world IDs, block time and score consistency, and three exact independent world replays.

| Bug | Push stalls detected (worlds) | Push open false alarms | Push quiet on recovery | Turn stalls detected (worlds) | Turn open false alarms | Turn quiet on recovery |
|---|---:|---:|---:|---:|---:|---:|
| A | 290/295 (15) | 0/16 | 1/1 | 219/219 (13) | 16/16 | 0/2 |
| B | 242/243 (12) | 0/33 | 0/0 | 194/195 (13) | 12/17 | 0/1 |
| C | 276/278 (14) | 0/28 | 0/1 | 196/197 (13) | 28/28 | 0/2 |
| Total | 808/816 (41) | 0/77 | 1/2 | 609/611 (39) | 56/61 | 0/5 |

All rates count half-second blocks or recovery events, not independent trials. Neither channel meets the pre-logged gate. No bug/channel had the required three observed clearing events. The turning shortfall additionally overcalled ordinary turns in every bug. In open clear turns, median expected yaw magnitude (2 × |steer|) was 2.045–2.058 rad/s across variants and median measured yaw magnitude was 0.886–1.010 rad/s. That mismatch is a candidate explanation. Calibrate a yaw reference on separate open worlds, then evaluate on fresh fixtures including more clearing events before driving reverse.

| Fixture | Food | Observed seconds | Integrated squared leg action | Time-weighted mean | Integrated slip | Time-weighted mean slip |
|---|---:|---:|---:|---:|---:|---:|
| Wall | 14/18 | 97.74 | 31.841 | 0.326 | 10198.593 | 104.344 |
| Pocket | 0/18 | 216.00 | 72.274 | 0.335 | 24762.395 | 114.641 |
| Wedge | 0/18 | 216.00 | 69.287 | 0.321 | 42461.149 | 196.579 |
| Tight | 18/18 | 61.30 | 19.453 | 0.317 | 4007.762 | 65.379 |

The squared leg action means were close while mean slip at the wedge was roughly triple the open mean. These describe different signals. The stock leg-action number excludes the bend command and neither number specifies metabolic energy, so the global budget remains outside this result.

[Raw output](../../library/results/reverse/passive_motion_20261210T195521549236Z.json), SHA-256 `1e2fc51764c43ee351ec5bbb1bbdcc9f9d9cb657c25b19606b9b4e8d319fff74`.
