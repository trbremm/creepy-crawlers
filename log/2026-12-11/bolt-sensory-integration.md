## BOLT sensory integration reference

Prediction before running. Put an explicit observation layer between the rolling-shell plant and the experiments. Give each channel an independent sample period and delivery delay, and keep physical state outside the controller port. Compare encoder odometry with short-window inertial odometry on normal and low-grip floor, at matched sensor timestamps. Expect the two motions to agree more closely on normal floor and to disagree on low grip, because the encoder follows the moving shell. An isolated compass disturbance should disagree with the gyro without the body actually turning. Use three seeds with and without simulated noise. The first bench is a planar reference for port timing and sensor conflict, with no new weights.

The [interactive sensor bench](../../docs/bolt/senses.html) adds the gyroscope, accelerometer, encoder, ambient-light and compass channels to the raw-motor plant via a timed packet interface. External control sees elapsed time and arrived packets. The comparison pairs estimates by sample timestamp and uses a stationary start and known starting aim. The stationary tilt fixture has scripted, separate pitch and roll excursions. In that fixture the gyro helps remove changing gravity from the accelerometer. It does not model a freely tumbling carriage. The ambient-light channel reports a scalar lux value near a lamp. Infrared is not part of this fixture.

Ran 30 deterministic trials, five fixtures at clean and noisy settings across three seeds, plus packet shape, timing and no-truth interface assertions. At the final shared sample (1.64 s) in clean runs:

| Fixture | Plant displacement | Encoder estimate | Accelerometer + gyro |
|---|---:|---:|---:|
| Normal roll | 77.8 cm | 77.4 cm | 77.8 cm |
| Low grip | 25.3 cm | 92.8 cm | 25.3 cm |
| Stationary tilt | 0 cm | 0 cm | 0 cm |

With simulated noise and bias, encoder–inertial disagreement was 3.1–4.5 cm on normal floor and 70.3–72.5 cm on low grip. Assuming a level accelerometer during the scripted tilt created 193.3 cm of false displacement, while tilt-corrected inertial error was 0 cm clean and 3.4–4.6 cm noisy. The clean magnetic fixture produced up to 45.3° of compass error on a straight roll, with zero gyro heading error. Clean inertial recovery is expected from deriving acceleration from the same planar plant at a known stationary start. These are designed conflicts and illustrative model parameters, not hardware measurements or evidence of usable long-duration dead reckoning.

Run `node volumes/bolt-senses.cjs /tmp/bolt-senses.json`. [Timed packets and scoring traces](../../volumes/results/bolt-sensory-integration-2026-12-11.json.gz).
