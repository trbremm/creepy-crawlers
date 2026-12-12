# Four small exams for BOLT motion sensing

The local packet and leveling references pass their clean checks. Stationary calibration handles constant bias, and a bias change after calibration still contaminates the acceleration reading. The shell test makes the hardest part explicit. Identical current encoder and accelerometer packets can correspond to different ground velocities. A fresh, independently valid reference velocity resolves this constructed ambiguity for as long as that reference remains valid. [Pre-run prediction](1632-bolt-motion-mini-exams-pre-run.md)

| Mini-exam | Input and output | Observed result |
|---|---|---|
| Packet timing | Acquisition ticks and arrivals → fixed-deadline field plus presence bit | 15/15 designated records correct across three arrival schedules. An arrival exactly at its deadline counted, an arrival one tick late did not, and an out-of-order late copy did not contaminate the next field. If presence is cut, missing and measured-zero readings become identical. |
| Constant and late bias | Stationary initialization and IMU samples → planar acceleration | Start calibration removed constant injected bias to numerical precision and preserved all 2.32 target bits. With the same bias injected after the stationary window, the corrected arm still reached 0.744 m/s² peak vector error. |
| Tilt | Gyro and accelerometer → gravity-leveled acceleration | Clean gyro leveling kept peak error below 0.05 m/s² on every validation grid. The zero-pitch/roll ablation reached 8.65 m/s² peak error. Its quantized outputs still retained all target bits on these grids, alongside 2.32 nuisance bits. Keeping the target bits alone would have accepted a badly distorted physical reading. |
| Shell versus ground motion | Current shell speed and acceleration, with or without a recent trusted speed → ground velocity or unknown | The shell-only arrow retained zero of 2.32 target bits and tracked the nuisance shell motion instead. The supplied speed reference recovered all 2.32 target bits at age 240 ms on the zero-acceleration suffix. It expired to unknown at age 280 ms in 75/75 held-out cases. These ages are exam settings. |

The inertial exams crossed five true planar acceleration vectors with five disturbances and read the output at acquisition ticks 34 and 52. Each mode used three grids and a fresh validation fold per grid, with 75 trials per fold. Sensor noise was disabled so the perturbations isolate bias or tilt. The shell exam used the same five-by-five grid design across three grids per fold. It was synthetic, with zero acceleration in the matched suffix and an independently correct speed supplied at the start. It did not test how to acquire the speed reference, acceleration integration under noise, or how long a reference remains reliable on BOLT.

The audit used the existing conditional-leakage probe at 0.025 and 0.05 in each port's units, alongside raw vector error. The packet exam retained one full bit about presence even when the value was zero. In the clean bias and tilt fixtures, the accepted reference outputs showed zero detected nuisance leakage at both widths. Late bias reached 2.32 nuisance bits and is a distinct calibration problem. The shell-only arm showed 2.32 nuisance bits. After expiry the unknown output carried zero target and nuisance bits. Lower leakage after expiry is expected because the port is intentionally silent.

## What stays separate

1. **Keep the timestamp and presence contract exact.** The buffer can be tested independently of velocity training. A missing packet advances the clock and carries no measurement.
2. **School calibration validity independently.** Use late drift, deliberate stationary pauses and false stillness during a smooth roll. Score when a bias estimate can be refreshed. Preserve the tested gravity transform while evaluating that change.
3. **School shell trust and reference renewal independently.** Feed matched shell speed with different ground motion, plus matched ground motion with different shell speed. Use the existing traction fixtures for onset, plateau and recovery. Score the trust flag and the rate of confident wrong answers before it can renew the bounded velocity reference.

The frozen velocity weights and live motor loop were left in place during these exams. The four local outcomes point to which ports to test next, and do not establish closed-loop or hardware performance.

## Reproduce

From the repository root, run `node sphero/check-motion-mini-exams.cjs mini-exam-results.json`. The [raw archive](../../sphero/results/bolt-motion-mini-exams-2026-12-11.json.gz) includes every probe row, timing decision and information result.
