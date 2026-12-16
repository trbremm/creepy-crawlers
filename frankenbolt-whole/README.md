# Frankenbolt's T1 body loop

[Run](t1-01.jsonl) · [Measured result](physical.json) · [Genome](genome.json) · [Compiled anatomy](board.json) · [Port tests](audit.json)

The PC ran the existing curious 107-spring tissue and recurrent motor field, receiving T1's telemetry over Bluetooth. Mendel assigns a presence site and component sites to each additional receptor. The same geometry combines these inputs with velocity habituation and unsigned light contrast. The output field also drives wheel, display and IR requests. There is no brightness goal. This is the fixed-body branch. No language model runs in the loop.

## One supervised encounter

T1 reported 4.19 V off charge. Across 44 packets, 16 nonzero requests reached the stabilized roll port. Speed eased from 20 to 14 units. The host requested stop after 1.724 s and measured 14 consecutive readings below 10 mm/s by the end. Peak displacement was 94.1 mm by the internal locator. After stopping, the host sent front and rear RGB and a matrix pixel, fed the acknowledged requests into subsequent samples, then switched those outputs off. Visual appearance was not independently measured.

| Connection | Evidence |
|---|---|
| Locator, planar velocity, acceleration inferred from velocity, derived speed, accelerometer and its magnitude, Euler attitude, quaternion, gyroscope, ambient light | Actual samples. The SDK flags its standalone speed bit as broken. Host time supplies elapsed time. |
| Voltage, battery state, charger, four infrared receivers | Power snapshot at connection. IR polled around the stationary portions, absent when stale. All four reported zero. |
| Impact, gyro saturation, calibrated north, incoming infrared message | Event adapters and synthetic tests. No such events observed. Calibration was not invoked. No verified physical IR messaging session. |
| Roll, heading, brake, front/back RGB, single matrix pixel | Live command paths. The enforced stop came from the host window. |
| Signed wheel pair, infrared output | Separate gated transports, mock dispatch only. No raw wheels or IR transmission in this run. The installed SDK labels the IR message argument mapping untested. |
| Prior applied roll, wheel pair, LEDs, pixel and IR | Copies of transport commands, distinct from measured motion. Only the armed outputs feed back during a physical session. |

Stabilized roll and direct wheels are alternative motor interfaces. Safety, calibration, firmware, sleep, configuration and autonomous firmware routines remain outside the behavioural field. The host limits time, speed, distance, initial stillness and freshness. No guard can guarantee stopping after Bluetooth loss.

All 44 recorded intents replayed exactly. Holding other readings and action feedback fixed, removing velocity changed 15 of 16 moving commands. Removing accelerometer input changed 14, light contrast changed five, and gyro changed two. Differences include absence of the channel's presence signal. These tests do not establish causal effects on physical trajectories. Offline component tests separately perturb each input while present, including synthetic channels. The 70 scalar checks include previous actions and derived channels.

Run offline with `python -m pandora verify frankenbolt-whole` and `.venv/Scripts/python.exe -m unittest sphero.test_whole sphero.check_hardware`. The physical entry point is `sphero.whole_t1`. Its default is observation only.

