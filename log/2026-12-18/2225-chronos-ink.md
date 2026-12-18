# A stroke from the moving volume

Starting from 7d238cb63. The [earlier lamp trace](../2026-12-17/2230-yang-lights.md)
and [real Voice deployment](../2026-12-16/2105-real-voice.md) suggested
checking actual device replies and keeping the same tissue on link loss.
Lookup L50 suggested a direct projection before adding a learned selector.
Reuse Escher contrast, its 25 pressure receptors, two elastic volumes and
13 hand outputs. Reuse the checked lamp packets from sphero/partner_link.py.

## What we supplied

Compass grows the same sheet in each animal. Thirteen fixed contacts
carry motion, rotation, motor, inquiry and addressed memory signals through
Escher. The first six tip loads reach the front and back lamps. Yang has
only blue at the rear. Four loads give Yin two endpoints on the panel,
one driven by intended heading and one by the integrated impulse. Three
more supply stroke colour. These mappings are supplied, not acquired.
The organs have no language model, drawing prompt or stored picture.
No evidence of intentional signalling or visual perception.

Prediction. Muting the Escher hand should extinguish light intent without
changing the saved motor or memory state. On a synthetic roll with a turn
and a link break this held. Without calibration the initial prototype
often painted white at (7,7). Both sheets together produced about 6.36
units of displacement under full pressure. A per-tip reference pulse
restored changing endpoints and colours.

## Physical exception

On the first run Yang acknowledged colour changes but Yin often returned
command errors. Accepted native segments included horizontal and 45 degree
lines. Requests including (6,4) to (3,3) failed. Keep native axis and
diagonal segments, sample other segments into individual pixels and send
a single pixel when the tips coincide. The next run acknowledged that
same (6,4) to (3,3) stroke. This tests the composite packet path, not an
exhaustive firmware rule. Acknowledgment cannot verify optical brightness.
At most one light job runs per device. It shares the Bluetooth transport
with drive commands, so motor latency can still vary.

## Link recovery

The preceding twin run ended around three minutes with two timeouts.
Those traces do not identify a radio fault. A timeout or prolonged
telemetry silence now initiates rediscovery of the original device type
and address. The worker stays alive. A new locator origin cancels pending
inquiry and directional credit. The next observation uses elapsed host
time, so the existing gap rule clears short integrations. Stop cancels
retries. A sleeping or unavailable toy may stay offline.

The transport fixture drops a link, presents a different ball first,
then supplies the correct one and presses Stop. A separate replay
checks that previously acquired contacts survive an interrupted roll.
Neither test physically forces a BLE failure.

Run in the BOLT environment from the repository root.

    python -B -m unittest pandora.test_value sphero.check_hardware pandora.test_chronos_pair pandora.test_chronos_confluence pandora.test_compass

Only public method and aggregate results are recorded. Local traces,
device identities and learned states stay outside Git.
