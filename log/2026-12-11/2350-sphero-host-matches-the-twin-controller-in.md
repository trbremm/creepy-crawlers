## 2026-12-11 23:50 — Sphero host matches the twin controller in replay

Prediction: [shared hardware port](2343-prediction-for-the-shared-sphero-hardware-port.md).

Fixed-input replay matched all 200 commands from the existing brake-on-bump controller (100 frames from one approach and two fresh controller processes). The trace included both movement and braking. Isolated host tests exercised the axis conversion, neutral command, no-drive observation, lost telemetry, non-finite output, and a worker deadline. The browser opened a three-sample fixture, scrubbed it, reset the cursor and returned to the twin. These checks cover the port and its consumer.

The BLE library imported on Windows with both model definitions and their requested sensor fields. One five-second BLE discovery pass in the recorded run found neither robot. There is no live-body evidence yet.

When the bodies become available, compare stationary sampling and measured displacement from straight and leftward pulses before estimating speed gain. A sign error implicates the axis or heading map. A direction match with variable delay implicates drive or observation timing. Keep the handwritten pulse for that test and the velocity-difference acceleration at its provisional port.

[Check output](../../sphero/results/hardware-port-20261211.txt)
