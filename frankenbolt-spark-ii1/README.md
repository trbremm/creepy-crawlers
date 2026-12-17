# Spark II.1 for Yin

This experimental descendant adds four operations inside the existing Spark II place and direction field. The genome supplies the update laws and constants. Learning and steering run in the offline volume with the original brake, effort, thump ear, archive and episodic replay.

* The place field reads log light relative to recent exposure and contrast. The other tissues still receive their original sensory values.
* Predicted momentum and actual applied roll give a speed envelope. Excess motion above a moving noise estimate suppresses the resistance write for that sample. The motion still contributes to odometry. An excess is ambiguous.
* Two consecutive low-velocity returns under effort along a signed axis can mark a landmark. A later nearby contact on that axis pulls the integrated position toward it. Four directional memories assume roughly axis-aligned repeated contacts. They can alias obstacles and miss rotated walls.
* A requested rest replays the last 512 map samples to find supported sites. It pulls their estimates toward the pooled mean, with less influence on well sampled sites. It conserves total signal and counts, keeps position and directional resistance, and consumes the pending samples once. The older lifetime dream still updates sensory forecast weights. There is no automatic sleep schedule.

## Reproduce

Use the lab Python environment with Node 22 from the repository root.

~~~powershell
python -m pandora grow "Let's do that. Give Yin Spark II.1 and try it in simulation first" --body Frankenbolt --test spark_ii1 --out fresh-ii1
python -m pandora verify frankenbolt-spark-ii1/paired
python -m unittest pandora.test_spark_ii1 pandora.test_spark_ii pandora.test_spark_live
~~~

[Controls](paired/controls.json) and [noise stress](paired/noise.json) use seeds 3301, 3328, 3343 and 3364. An external test driver repeats four directions in a rolling twin for 640 observations at 10 Hz. Illumination changes, drag, velocity bias, noise and external accelerations are supplied by the bench. None of their labels or true positions enter the field. The disabled extension reproduces the parent field on these inputs. The external score is computed for observation in every arm, including where it is disconnected from the write. Only the simulator knows when a shove was applied.

| Fixed inputs | Standard noise | Higher noise |
|---|---:|---:|
| Velocity noise per axis (m/s) | .0006 | .025 |
| Spark II position error (cm) | 4.73 | 7.99 |
| Spark II.1 position error (cm) | 2.44 | 8.01 |
| Shoves flagged out of 28 | 21 | 14 |
| Other frames flagged out of 2532 | 0 | 108 |
| Frozen prediction loss before rest | .22555 | .29084 |
| After pooled rest | .22428 | .25552 |
| After moving past readings | .24884 | .29079 |

Disabling contact correction restored the standard-noise error to 4.73 cm. With high noise the fixed impulse threshold gave 21 hits and 483 other flags. The learned threshold reduced false alarms at a cost. Standard-noise saturation fell from 2532 to 14 out of 2560 samples. The adaptive and original light codes have different scales. Compare their saturation fractions, not their raw losses.

For each rest comparison, both frozen maps see the same next 96 observations. Loss sums gain-weighted squared errors for light and vertical acceleration. Pooled rest helped on two of four standard-noise seeds. The alternative spreads contact corrections backward in time and changes sample addresses. The older [pilot](paired/pilot.json) informed this comparison.

[Closed-loop lives](paired/lives.json) use the actual brain and rolling twin for 256 steps per start. Four box and four open starts per arm. Restart includes a separate process, a lifetime dream and a ten-packet continuation. See [means](paired/results.json). Both brains moved over 45 mm from all four corner starts. Spark II.1 averaged 11 powered steps below 0.4 mm there versus 7.25 for Spark II. Different paths and power budgets limit causal attribution.

## Local use

The optional private audit is python -m pandora.spark_ii1_trace SESSION_DIRECTORY. It holds out the last 96 frames. No simulator labels exist on this trace. The private stage command python -m pandora.spark_ii1_live copies a verified completed Spark II lineage once. The previous map stays in the parent file. A new physical session resets local coordinates, transient history and exposure since the robot may have moved. The archive and learned forecast tissue persist. Before live use, python -m pandora.spark_ii1_yin tests disposable copies in the twin. The opt-in dashboard setting is PANDORA_YIN_CORE=spark_ii1. No test starts hardware.
