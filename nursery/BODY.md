# First light · original BOLT

The first real observation belongs to the owner. We did **no scan, connection or motion**. This checkout targets the original [SB- BOLT over Bluetooth Low Energy](https://help.sphero.com/sphero-support/connecting-bolt), with an 8×8 matrix. [BOLT+](https://help.sphero.com/sphero-support/connecting-bolt-plus) has a screen and BP- name. Neither BOLT+ nor SPRK+ is accepted. A matching advertised name and address select a device. They cannot establish firmware compatibility or authenticate it.

## Rehearse without radio

Run from the project root. Use a fresh filename and a disposable individual for the rehearsal.

~~~powershell
python sphero/light_compass.py demo --out shade-rehearsal.jsonl
python -m nursery.body shade-rehearsal.jsonl
python -m nursery create ../rehearsal
python -m nursery import ../rehearsal shade-rehearsal.jsonl
python -m nursery wake ../rehearsal
python -B -m unittest sphero.check_hardware sphero.check_light_compass
~~~

The synthetic 12 s file gave 120 rows at 10 Hz. The three median levels were 300.21, 47.99 and 294.79 lux. The first third had a population standard deviation of 2.11 lux. These numbers come from a sine function in [demo](../sphero/light_compass.py). They say nothing about detector precision. The import path is a recording. A source field in a file cannot certify physical contact.

The existing 21 tests passed with Node and the hardware Python below, including SDK channel decoding, stale stream and stop fixtures. The SDK test can skip outside that environment. We also exercised [capture](body.py) with the fake body in [check_light_compass](../sphero/check_light_compass.py) in place of the scanned class. Three delivered samples survived at 200, 30 and 198 lux. A wrong address never woke the fake. A silent stream timed out, disabled sensing and closed. The partial file was rejected before the first yield.

## The owner's stationary episode

1. Save a fresh individual for the encounter. Keep its original seed and pre-contact anatomy. Back up the entire home before and after the session. Use the existing hardware Python below or [install the pinned environment](../sphero/ARRIVAL.md) with NumPy for the nursery. It uses the community spherov2 0.12.1 adapter and bleak 1.1.1. Sphero's app documentation describes the device separately.
2. Place one charged, stationary ball on a level, contained floor away from drops. Close other robot clients. Verify its displayed name against the scan. Note the firmware version if known, room, surface, lamp and LED conditions with the session. Stop here on uncertainty.
3. Only when present and ready, replace MY_HOME with the selected directory. These commands use the radio.

~~~powershell
$py = "$env:LOCALAPPDATA\CreepyCrawlers\bolt-venv\Scripts\python.exe"
& $py -m nursery create MY_HOME
& $py sphero/hardware.py scan
$address = Read-Host "Exact address for the matching SB- name"
& $py -m nursery observe MY_HOME --address $address
& $py -m nursery wake MY_HOME
~~~

4. Hold still for the first five seconds. At the second cue shade the sensor with a card without touching the shell. Remove the card at the third. Keep lights and other conditions fixed. Ctrl+C interrupts the recorder. Its cleanup attempts to disable the stream and disconnect. The nursery has **no physical drive command** to cancel. Preserve even a partial file and choose a new recording for another try.
5. The first delivered sample anchors host time. The owner sees prompts during acquisition. Neural replay uses a complete file after disconnect. Keep the original JSONL with the individual. Run `python -m nursery.body FILE` to check median and worst arrival gaps, baseline scatter and the three medians. Inspect the first changed sample and its forecast error. Repeat without a card before crediting a response to shade. Baseline variation includes room drift. Time a separately filmed shutter transition to estimate end-to-end delay.

## What crosses the boundary

[Manufacturer features](https://help.sphero.com/sphero-support/bolt-features), [Edu sensor units](https://sites.google.com/sphero.com/sphero-edu-javascript-wiki/sensors) and [movement](https://sites.google.com/sphero.com/sphero-edu-javascript-wiki/movement) describe device capabilities. We inspected the installed BOLT sensor dictionaries, methods, scanner and BLE adapter. SDK declarations alone do not prove that a command works on this ball.

For **every row**, physical latency, jitter, noise, effective resolution, simultaneous availability in motion and firmware version limits remain unmeasured. Intervals below are host requests. Blank or unsupported ports are absent, never inferred as zero. Check the same body again after a firmware or mounting change. The nursery records stationary ambient light and yaw only.

| Port and frame | Path and timing | Calibration, gaps and limits |
|---|---|---|
| Ambient light, scalar lux, manufacturer range 0–100,000 | Extended stream, requested 100 ms | Fix LEDs and lamp, compare shade/reference. SDK metadata lists 120000 at both bounds, so avoid normalization by this field. |
| Relative attitude, yaw in signed degrees | Firmware attitude, same callback as lux. Other runtime also exposes pitch and roll. SDK quaternion available separately. | Check zero, axis sign and wrap at ±180°. This supplies no north bearing. Compass calibration spins the robot and is excluded. |
| Accelerometer, body right/forward/vertical, g | [hardware.py](../sphero/hardware.py) listen requests 10–100 ms, motion host 100 ms | Measure still offsets and tilt. Missing stream times out. A peak, integrated impulse, firmware collision event and inferred obstacle are separate computations. |
| Angular rates, body axes | SDK extended gyro. Edu describes °/s. No nursery request. | Verify axis, bias and gain with measured turns. SDK limits differ from Edu. |
| Locator and velocity estimates | Motion host 100 ms, right/forward cm and cm/s mapped to forward/left m and m/s. | Reset origin and verify heading, distance and slip. Its acceleration estimate differences velocities, with a zero initial placeholder. SDK marks scalar speed unreliable. No independent shaft-current sense here. |
| Collision, IR, compass | SDK collision callback after configuration, IR read/message interfaces, north notification | No requests here. Characterize thresholds, orientation, occlusion and magnetic disturbances before use. |
| Battery, link | SDK voltage query scaled by 1/100 V per code, charger and status events. BLE connection and host receipt times. | Voltage is unqueried. Sensor silence does not diagnose battery or radio cause. |
| Drive and stop | Separate armed host at 100 ms requests. Heading in integer degrees relative to aim, speed in motor units. Direct mode uses signed integer left/right, stabilization off, zero means motor off. | Measure gain, dead band, stopping distance and lag on each surface. Sent command and observed movement differ. No physical actuator exposed here. |
| Visual and IR output | SDK 8×8 matrix, front/rear RGB, IR messaging, on command | No writes here. Test optical feedback and IR range before combining with sensing. |

[Stationary recorder](../sphero/light_compass.py) retains exported lux and yaw, monotonic host timestamps and elapsed seconds, without smoothing. No BLE bytes, device timestamps or unused attitude axes are preserved. Missing required fields fail the recording. It waits up to three seconds for a first packet and one second thereafter per queue read. Delayed arrivals keep their gaps. The adapter rejects incomplete, spinning and out-of-order episodes. Relative ms, light, yaw and the untouched sample row pass to the nursery. The stationary adapter supplies no displacement. In simulation the body advances every 5 ms, reports every 100 ms and gives the reader one endpoint every 800 ms. The same reader receives every recorded sample. A forecast per step has different time horizons here.

## Before the first motor experiment

The separate [motion host](../sphero/hardware.py) budgets 200 ms for controller replies and 400 ms for stale observations, with cleanup attempting neutral. Its offline stream-loss fixture recorded roll, stop, close. A broken radio can prevent stop delivery and a blocked host can miss deadlines. A successful SDK return cannot establish braking. **Keep movement unavailable** until an independent device-side expiry or external interlock, neutral response, forced disconnect, host freeze and manual stop have all been verified under containment. The nursery does not implement that physical interlock.

After qualification, start a separate explicitly authorized and supervised trial. Use [body characterization](../sphero/BODY.md), one short low-power pulse bounded by measured safe travel, then neutral and a stationary interval. Compare independent video motion to host logs. Abort on unexpected motion or lost telemetry and return to passive recording. No candidate receives the connection or motor authority.
