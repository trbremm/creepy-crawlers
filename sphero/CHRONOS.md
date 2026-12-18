# Chronos BOLT

Run `.\Chronos-Page.cmd` and open http://127.0.0.1:8735/ on this computer.
Scan, select the BOLT if several are present, then press Start. The
session continues until Stop or Esc. Closing the tab leaves the host
running. Reopening the link restores the current session.

Motor sets the strength of the next forward pulse from 0 to 255.
The initial setting is 255. Moving the slider to zero leaves the
volume running. The volume can listen, wait or reuse a previous
observation between pulses. Its receptor still waits for quiet before
asking again. The practice data comes from low-speed simulations.
Check whether the same timing still makes sense at higher settings.

The square marks the locator origin, orange marks requests and green
marks the latest position. The trail includes the last 600 samples.
Gaps in telemetry break the line. The meters show the last eight seconds.
Motor shows requested strength. The locator can drift and velocity
alone cannot distinguish a shove from delivered motor effort.

## Command line

- `.\Chronos-BOLT.cmd --arm` runs until Ctrl+C. To select a specific
  device supply `--address ADDRESS`.
- `.\Chronos-BOLT.cmd` runs the original five-second simulated comparisons
  with a three-probe budget at 20 units. See the [experiment](../log/2026-12-18/1810-chronos-value.md).
- `.\Chronos-BOLT.cmd --review "PATH-TO-RECORDING.jsonl"` reports requested
  probes and responses. Recordings stay under
  `%LOCALAPPDATA%\CreepyCrawlers\chronos-trials`.

For an independent first-pulse check, pass `--centers "PATH-TO-POINTS.json"`
with the review. Supply idle and response arrays of [x,y] centers from a
fixed overhead camera, at least five before and three during the response.
Compare excursion to two pixels and three times the maximum idle jitter.
Check the first speed response and the following decision against the video.
