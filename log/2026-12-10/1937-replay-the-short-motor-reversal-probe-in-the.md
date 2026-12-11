## 2026-12-10 19:37 — Replay the short motor reversal probe in the reverse toy

The reverse page now has a Short-pulse probe mode. The shelf gear plays beside any of the four hand arms with matched geometry and a shared forward start. Each trial reports the release time, motor recovery, reverse time and food outcome.

`BEND=leaky FOLLOW=follow_chain_avg_s3 /workspace/work/motor-venv/bin/python library/export_motor_reverse_probe.py library/results/reverse/motor_probe_20261210T151001250443Z.json` recorded the first turn stall in each obstructed fixture, the first open start and the first push stall. All 25 Python replays matched their full raw-result rows before export. Playwright on Cloud checked both recording modes, all controller choices, scene switching and playback controls at 1280 and 390 CSS pixels.
