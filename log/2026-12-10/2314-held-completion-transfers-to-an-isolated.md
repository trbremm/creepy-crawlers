## 2026-12-10 23:14 — Held completion transfers to an isolated tentacle bend

[Fixed protocol](2313-pre-run-held-completion-on-a-tentacle-bend.md). Cloud command: `MUJOCO_GL=disable /workspace/work/motor-venv/bin/python walk/tentacle_completion_probe.py`; installed the project's MuJoCo dependency in the Cloud venv (MuJoCo 4.1.0). Used the stock 8/12/16-segment arm, no learned reach or grasp, one motor and two requested opposing bends per run.

| Fixture | Controller | First completion | Second completion | Repeat drive, both requests | Contact-budget stops |
|---|---|---:|---:|---:|---:|
| Clear | Rolling | 24/24 | 24/24 | 48/48 | 0/48 |
| Clear | Held | 24/24 | 24/24 | 0/48 | 0/48 |
| Wall | Rolling | 0/24 | 0/24 | 0/48 | 48/48 |
| Wall | Held | 0/24 | 0/24 | 0/48 | 48/48 |

Clear rolling bends used medians of 29 and 25 powered control ticks; held bends used eight each. Both wall arms used 18 powered ticks and stopped on load. The second opposite bend near a wall still hit the budget in every run; these fixture runs do not show escape or recovery from the wall. The two arms nevertheless show separate load-stop behavior and rearm for the second request. No learned grasp or live feeding behavior changed.

[Raw output](../../walk/results/tentacle_completion_20261210T221326864252Z.json), SHA-256 `64d99efe7241de7a9d46dbeeb8d7fcf7bf89e76d0cd8baff7209d5f8418475be`. Verified all 96 unique rows and nine exact arm-world replays. The on-site comparison replays one matched 12-segment start per fixture using the recorded MuJoCo positions.

The browser replay passed fixture, scrubbing, and playback checks at desktop and mobile widths.
