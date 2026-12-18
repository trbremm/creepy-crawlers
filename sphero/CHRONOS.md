# Chronos twins

Run `.\Chronos-Page.cmd` and open http://127.0.0.1:8735/ on this computer.
Scan once for both balls. Yin uses BOLT and Yang uses SPRK+. Select
the devices if several appear, then press Start both or start either
one independently. Each has a separate Chronos worker and recording.
Stop affects its own panel. Stop both or Esc ends both sessions.
Closing the tab leaves the host running. Reopen the link to reconnect.
Restart server ends both sessions and cancels retries, then opens a
fresh server on the same port. The page reloads automatically. Scan
again to select devices. The startup brains and motor defaults return.
Each locator has its own origin and heading. The paths cannot measure
distance between the balls.

Motor sets the strength of the next pulse from 0 to 255.
The initial setting is 255. Moving the slider to zero leaves the
volume running. The volume can listen, wait or reuse a previous
observation between pulses. Its receptor still waits for quiet before
asking again. Compass practices across the full motor range using
separate short-pulse response models for each body.

The square marks the locator origin, orange marks requests and green
marks the latest position. The trail includes the last 600 samples.
Gaps in telemetry break the line. The meters show the last eight seconds.
Motor shows requested strength. The locator can drift and velocity
alone cannot distinguish a shove from delivered motor effort.

## Experimental acceleration integrator

Launch the local server with `.\Chronos-Page.cmd --gland` for both
boards. The display adds gland gain and a signed, short-memory estimate
of forward velocity change in m/s. It does not replace the locator.
The plain launcher selects Compass under Chorus. Run
`python -B -m pandora.chronos_gland` for offline comparisons.

## Chorus experiment

Select Chorus independently on either idle panel, or launch both with
`.\Chronos-Page.cmd --chorus`. The two bodies have separate learning
histories. Start creates fresh tissue. Stop ends the session. The
dashboard does not reload earlier memories. The offline restart test
restores a full checkpoint, including a movement still awaiting feedback.

Chorus adds three gyro traces, a memory address and the number of earlier
outcomes at that address. The gyro display assumes degrees per second.
Confirm units and signs independently on each device. Incomplete IMU
means the reader lacks a full packet or a continuous sampling interval.
Chorus 2 (Compass) reads a continuous vector from opposing x and y
contacts. Only the SDK adapter rounds to whole degrees. Travel along
the requested direction reinforces memory of the measured displacement.
The locator trail remains an estimate. The three-contact Chorus 1
genome remains available as `bolt-chorus` for the original study.

Compass grows an Escher sheet and pen motors. Chorus displacements,
integrator sites, inquiry activity and heading enter the sheet alongside
its own previous activity. The host relays the other ball's acknowledged
lamp values. This is a local digital link. Neither ball needs line of sight.
The relay enters expression only. Each brain projects its own activity
to colour through seeded contacts without a colour legend.

Yin's 8 by 8 display shows a stroke with its second tip in the front
lamp colour. A reward gland changes only the four pen outputs after
acknowledgment. It compares the direction of that stroke with the
requested heading at drawing time. Top of the grid means forward,
left means left. This is an internal reference, independent of magnetic
north. Yang has a main RGB lamp and blue rear lamp. There is no evidence
yet of learned shared meanings. In each trace,
`mind.ink` is requested and `mind.lamp.applied` is the latest complete
device acknowledgment. A partial write can change the LEDs before
acknowledgment. Stop requests a blank display.

If a Bluetooth request times out or telemetry stalls, the dashboard
rescans for the same address and model. The same worker keeps the
learned contacts. On reconnection the locator starts over and an
unfinished roll is discarded. Stop cancels further retries. Refresh
the page after a server restart to get the current control token.

Use `python -B -m pandora.compass` for the two-dimensional Compass trials.
Use `python -B -m pandora.chronos_confluence --slot-fixture` only for the historical synthetic
[paired study](../log/2026-12-18/2147-chronos-confluence.md).

## BOLT command line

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
