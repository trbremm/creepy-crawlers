# Two pauses on T1

## Website controls

Launch with `.venv/Scripts/python.exe -m pandora ui --no-browser --port 52526 --lan 192.168.2.23/24 --t1-control` on this home network. Everyone on that subnet can operate T1. The loopback page shares the same controls. Start opens one run directly. Stop ends it. In exploration, impact notifications no longer force a stop. Decoded values reach the volume and unknown packets remain in the trace. Supervise on a clear floor and use Stop if T1 bumps into something. Keep the initiating page visible. Stop requests are handled inside the motion loop. A lost heartbeat expires after 1.6 seconds plus processing and transport delays. Stop controls only this website's sessions.

The current transport omits position and integrates speed for display only. There is no distance limit. After a single stillness baseline the brain runs continuously until Stop, disconnection or a fault. No scheduled rests or session timer. The 20-unit cap and power, speed and telemetry checks remain. An ordinary stop checkpoints the current experience. Wait for a complete stop before approaching. The earlier session below used the previous locator-based transport.

## Senses

Open Senses on the T1 panel. Green switches pass inputs to the brain. The dot means at least one sample arrived during this run, even if muted. Changes apply on the next brain frame and persist between runs until restored or the server restarts. Stop, telemetry checks and the physical stabilizer operate independently. All off leaves ongoing neural activity, familiarity decay and deformation intact. Log entries keep the raw telemetry, the list of disconnected groups and the exact sample sent to the brain.

Orientation removes attitude and quaternion together. Compass only removes explicit north events. Odometry removes velocity, speed and derived acceleration, including the direct velocity input to familiarity. Light holds its last value, so restoring it can expose a change accumulated during the cut. Battery and actuator feedback switches only affect what the brain senses.

Run `python -m pandora.sense_replay` for [session 8](session-0008/senses.json). Of 2,104 moving commands, 1,894 pointed between 300° inclusive and 345° exclusive. No explicit north readings arrived. With all inputs disconnected, a fresh brain aimed into that sector on all 2,202 active frames. The mean was 324.8° in command coordinates. This isolates an internal directional preference in the current controller. It does not identify a geographic heading or predict an alternative physical trajectory.

## Two additional memory volumes

The [Mendel extension](../mendel/rings.py) reads the existing bit_ring_b4_s2 shelf weights. One six-slice mirrored ring receives each component of sensed velocity. Their twelve outputs enter unused spring contacts. The designer chose these connections. The volume continues to supply motor intent. Existing checkpoints retain all previous tissue and start with empty rings on the first extended run. New checkpoints include both rings.

Switch off Ring readout to disconnect their influence while they keep listening. Switch off Odometry to stop writing new velocity, letting earlier traces persist. All off combines both interventions.

Run `python -m pandora.rings` for the [offline checks](rings.json). Six signed motion samples followed by 100 silent samples left opposite states on each axis. Transplanting only those states changed 7/20 and 17/20 probe commands, with zero differences after disconnecting the readout. A restart after frame 500 exactly reproduced the remaining session 8 replay. The 300–345 degree sector still contained 1,996 of 2,165 moving commands with rings. No evidence yet of more varied exploration in a real body.

## Thump check and phase sweep

The retired gesture check listens to a second of quiet, then accepts the compiled listening boardâ€™s frozen tap field, a collision notification or a physical nudge detected by inertial sensors. The latter is a manual fallback. The ear remains available offline. Eight quiet frames must follow. This tests live sensing, without certifying that every collision will be detected. The listening board has no motor authority.

Run `node pandora/thump.mjs --scan` to reproduce [the sweep](phase.json). We added a synthetic 0.25 g Gaussian pulse to the recorded quiet accelerometer Z channel, shifting its centre through one 104.78 ms sample gap. The 12 ms standard deviation pulse was detected at 31 of 64 offsets. At 35 and 75 ms all offsets registered. The untouched trace gave zero peaks. These are paired offsets in one gap, not independent trials or measured physical taps. The moirÃ© analogy suggests varying relative phase to expose sampling gaps. It cannot reconstruct an unknown event from absent data.

## Earlier session

The validated whole-body genome supplied the live volume. No hive process chose an action. Replaying all 44 previous frames reconstructed the initial state. Each completed window saves familiarity, deformation and recurrent activity. A physical reconnect resets light baseline and time, suspending decay while offline. No place map is inherited.

One window completed with 13 quiet frames at the end. Window two reloaded the checkpoint. T1 moved roughly along the same diagonal again. Odometry reached 19.6 cm net before an invalid locator value halted the run. The SDK also dropped three collision notifications due to a packet size mismatch. Actual contact is unknown. A sensor-only reconnect and locator reset did not restore position. A later 24-frame inertial check looked quiet. The adapter now treats undecodable notifications as a reason to stop. Require healthy telemetry and a verified collision callback before more motion.

At 4.02 s the volume requested zero, then a short reverse heading. At 9.37 s it requested zero again before telemetry failed. Removing only initial familiarity in each window yielded speeds 13 and 10 at those instants. Suppressing light changes yielded 8 and 6. The same observations were replayed including actual effector feedback. This isolates influences on commands. It cannot identify what caused the light change or predict a different physical path.

Run `python -m pandora verify frankenbolt-roam` and `python -m pandora.roam_report frankenbolt-roam` offline. All 87 recorded intents match. The last completed window is the automatic resume point. Window two has a separate recovered partial snapshot. The final stationary lights stage was never reached. Raw wheels and IR transmission remained disabled.

