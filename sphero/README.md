# Sphero virtual twin

Try the [robot genome shelf](../volumes/robots/README.md) to compile the fixed Frankenbolt experiment and replay direct BOLT commands offline.

Run the browser bench from the repository root with `python -m http.server 3000 --directory docs`, then open `/sphero/`. The beetle pushes the simulated ball. Choose a stationary, approaching, or receding target, vary launch speed, heading, or restitution, and scrub the sampled acceleration trace. Export saves the three trials with telemetry and simulator truth.

[Knock twice](../docs/bolt/echo.html) runs the planar BOLT listener offline. See the [sensor and wheel interface, school and tests](../cns/BOLT.md).

Try the [mapped thumper](../docs/bolt/index.html) with **Plant thumper**, then **Return**. For a stationary robot, start with [First listen](ARRIVAL.md).

**The balls have arrived?** Start with [Day one](DAY_ONE.md): `python sphero/day_one.py --demo` rehearses it, `--address` runs it. The ball measures its own body (a body card) before any loop is closed on it.

## Hear taps through a surface

[Open the listening bench](https://trbremm.github.io/creepy-crawlers/bolt/taps.html) on a phone or load a local BOLT recording. The phone and the BOLT are separate experiments. The page can use a detected rhythm to start or pause a simulated search. It never drives hardware.

For BOLT use the hardware environment below. Set `$bolt` to the address from the scan. Use a fresh filename per trial.

```powershell
& $spheroPython sphero/hardware.py scan
& $spheroPython sphero/hardware.py listen --address $bolt --seconds 30 --interval-ms 20 --out table-near.jsonl
```

Leave the ball stationary. The recorder wakes it and requests accelerometer data only. Keep the first second quiet. Try a single knock, a pair about 0.3 seconds apart and a pair about 0.8 seconds apart. Leave several seconds between groups. Include quiet recordings and separate near and far trials. Repeat on the couch and at 100 ms. Open each JSONL on the bench and compare the reported events against what you tapped. The displayed Hz uses host callback times. Requested and delivered timing can differ. The detector assumes a fixed pose throughout.

Run `node sphero/check-taps.cjs` for the synthetic rhythm and rolling comparisons and `python -B -m unittest sphero.check_hardware` for the fake hardware tests.

Run the browser bench from the repository root with `python -m http.server 3000 --directory docs`, then open `/sphero/impacts.html`. The diagnostic shows the rolling sphere and its target. Choose a stationary, approaching, or receding target, vary launch speed, heading, or restitution, and scrub the sampled acceleration trace. Export saves the three trials with telemetry and simulator truth.

## Run shelf controllers headless

```sh
node sphero/run.mjs --out /tmp/sphero-trials.json
node sphero/run.mjs --controller sphero/brake-on-bump.mjs --mode approaching --seed 29
node --test sphero/check.mjs
```

Pass a module exporting `createController()`. It returns a function called at the observation rate, every 20 ms by default. Each call receives `{t, position, velocity, acceleration, command}` and returns `{speed, heading}`. Motion is in a fixed arena frame with position in metres, speed in m/s, acceleration in m/s², and heading in radians counterclockwise from the positive x-axis. `command` echoes the previous speed and heading. An adapter for a shelf part can rescale or rotate those inputs at its port and keep its own recurrent state. The runner creates a new controller per trial.

`--parameters settings.json` overrides the [defaults](../docs/sphero/twin.mjs), including effective mass, rolling drag, motor lag, traction, restitution, and observation noise. `--speed` sets the open-loop approach speed and how the comparison positions its target. A custom controller can choose any approach and may change or miss the impact. For a different arena or finite-mass target, import `createTwin` and supply the initial positions, velocities, radii, and target mass. Omitting target mass prescribes its motion. Target paths are free to leave the arena, and boundaries affect the robot. Physics uses swept disk contacts with frictionless normal impulses. A heavily squeezed robot between a prescribed target and a wall can exceed the simulator's contact limit.

## What to compare

The [BOLT sensor bench](../docs/bolt/senses.html) is a separate raw-motor experiment. In `docs/bolt/sensors.js`, `runSensorTrial(options, controller)` passes the controller `{t, packets}` and accepts a signed left/right motor pair. A packet carries its sensor, sample and delivery times, and readings. The evaluator's separate trace holds true position, attitude and velocity. Timing overrides on `SensorRig` use 20 ms plant ticks. Gyro rates are in degrees per second, acceleration in g, encoders in cm/s, light in lux and compass heading in degrees. The defaults are provisional. Run `node volumes/bolt-senses.cjs` to check the fixtures.

The [compiled sensory experiment](../log/2026-12-11/1632-bolt-compiled-senses.md) replays those sensor fixtures through an exact shelf capacitor and latch to register persistent encoder–inertial disagreement. The report includes the build and verification commands.

The [live BOLT circuit](../log/2026-12-11/1632-bolt-live-brain.md) uses the same shelf parts to govern a frozen motor volume in the twin. Its report covers the packet and raw motor ports, paired trials, and the handwritten policies to replace.

The [BOLT velocity school](../log/2026-12-11/1632-bolt-motion-school.md) independently compares a temporal field and its current-only control against the bounded and legacy observers. The report includes the frozen stress exam, information audits and the remaining slip failure.

The [motion mini-exams](../log/2026-12-11/1632-bolt-motion-mini-exams.md) isolate packet timing, stationary bias, tilt and shell ambiguity with exact controls.

The browser shows measured and expected forward speed while you scrub the trace. The expected speed is the twin's unimpeded motor response. The frozen shelf effort cell accumulates misses along the commanded heading. An acceleration spike and a sustained deficit appear separately. Run the fixed passive comparison with `node sphero/check-motion-shortfall.mjs` and pass a new JSON path to retain the traces. The [BOLT twin run](../docs/bolt/index.html) puts the live memory pilot beside a handwritten controller. Both use the same floor patch, checkpoint course, physics and motor queue.

For a straight drive in the default presets, all three trials match contact location and pre-impact robot speed. The approach velocity of the target changes the normal closing speed. The sampled acceleration includes motor drive, drag and the contact impulse averaged over the observation interval. It is an arena-frame estimate with optional noise. Target speed, contact normal, true poses, and impulse are stored under `truth` for scoring. Controllers see telemetry only.

The disk model uses generic parameters. It omits shell spin, floor slip, surface-dependent contact duration and proprietary sensor or motor behavior. When the hardware is available, estimate motor lag and drag from unimpeded rolls, then profile the available telemetry and compare stop and impact traces before fitting contact parameters.

## School a raw motor volume

```sh
node sphero/school-motor-data.cjs /tmp/bolt-teacher.json
python sphero/school-motor.py /tmp/bolt-teacher.json /tmp/bolt-motor-volume.js
node sphero/check-motor-volume.cjs /tmp/bolt-motor-volume.js /tmp/bolt-motor-check.json
```

The teacher is the lower-effort action-trial controller. Each record stores the delayed field inputs and the raw motor powers it chose. The school trains two locally wired rings with fast and slow update rates, averaging the three neighbours at each point. Mirror augmentation swaps the left and right motor sockets. After the fixed-density phase it learns with varied point densities and angular jitter. A control sees the same field and data with state reset each tick.

To label recovery paths with the first six trained models and school a second set, run:

```sh
node sphero/school-motor-data.cjs /tmp/bolt-aggregate.json 72 /tmp/bolt-motor-volume.js
python sphero/school-motor.py /tmp/bolt-aggregate.json /tmp/bolt-motor-recovery.js --no-motor-history
node sphero/check-motor-volume.cjs /tmp/bolt-motor-recovery.js /tmp/bolt-fresh-check.json fresh
```

To fit the local held-relief port with the recovery weights frozen:

```sh
node sphero/school-settle.cjs /tmp/bolt-motor-recovery.js /tmp/bolt-motor-relief.js
node sphero/check-motor-volume.cjs /tmp/bolt-motor-relief.js /tmp/bolt-relief-check.json relief /tmp/bolt-motor-recovery.js
```

In the side-by-side course the seed-11 recall sockets receive noisy forward acceleration after 60 ms. The two stored outcomes write along the body axis, scaled by the remaining distance (up to 1 m); the beacon supplies the two-dimensional goal. The frozen motor reads this combined goal and delayed pose. Both spheres apply commands after 80 ms. Use arrows, WASD, or the on-screen pad to control the manual sphere, move a checkpoint by clicking a course, and swap the pilot's stored outcomes during a run.

## Motion confidence and probing

Run `node sphero/check-motion-confidence.mjs` to compare a 120 ms probe with continuing beacon pursuit from matched states. Run `node volumes/check-bolt-confirmation.mjs` for the separate bounded-confirmation compiler check. The [experiment report](../log/2026-12-11/1658-bolt-motion-confidence-and-the-value-of-probing.md) includes the held-out outcomes and training decision.

Run `node sphero/check-arrival-probe.mjs` for the follow-up reverse/forward excitation tested against two competing motion forecasts. The [command-arrival report](../log/2026-12-11/1704-bolt-arrival-probe-resolves-traction-before.md) compares diagnostic accuracy with the value of confidence to the chooser.

Run `node sphero/check-tree-memory.mjs` to replay the two-memory curved fork, signals arena and frozen motor with exchanged outcomes, silenced branches and reversed cues. The [swap report](../log/2026-12-11/1714-bolt-motor-replay-follows-the-stored-branch.md) gives the causal controls and physical stroke measurements.

Run `node sphero/school-tree-recall.mjs` to train the curved fork's shared recall input with the arena and motor frozen. The [school report](../log/2026-12-11/1719-local-bolt-recall-switches-on-cue-but-misses.md) covers missing samples, contradictory evidence and floor transitions during rolling.

Open the [interactive memory arena](../docs/bolt/recall.html) to play held-out cue histories, compare the stateful and current-only recall rules, or swap outcomes at a chosen tick. The two rolling traces show loss and recovery of grip. Rebuild the compact browser inputs from the archived school with `node sphero/export-recall-toy.mjs`.

Run `node sphero/school-experience.mjs` for the live rolling-sphere school on delayed satisfaction and plastic recall writes. In the BOLT twin run, switch between the two practice histories to transplant acquired writes into the same pilot. Practice again runs 16 fresh individual approaches. [Experiment and matched controls](../log/2026-12-11/2154-bolt-local-consequence-traces-and-memory.md).

## Run on a SPRK+ or BOLT

The PC runs the brain and exchanges observations and roll commands with each robot over Bluetooth Low Energy. Each session selects one body by address and creates one fresh controller. [Sphero Edu for Windows supports both models](https://help.sphero.com/sphero-support/sphero-edu-device-compatibility). The host runner uses the community [SpheroV2 SDK](https://pypi.org/project/spherov2/0.12.1/) and Bleak.

From the repository root in PowerShell, with Python and Node installed:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r sphero/requirements-hardware.txt
$spheroPython = '.\.venv\Scripts\python.exe'
& $spheroPython sphero/hardware.py scan
```

Charge and wake the robots, then disconnect Sphero Edu before opening a host session. Set `$sprk` and `$bolt` to the corresponding addresses printed by `scan`. Start with separate stationary recordings:

```powershell
& $spheroPython sphero/hardware.py observe --address $sprk --out sprk-still.jsonl
& $spheroPython sphero/hardware.py observe --address $bolt --out bolt-still.jsonl
```

Next, clear a level floor area and commission one robot at a time. The pulse is scheduled for about 0.3 seconds at 20 device motor units, with the remaining time used to record the stop. Use a second recording and `--bearing 90` to check the leftward direction as well as straight ahead. Compare odometry with marked floor directions and measure speed and stop latency for each body.

```powershell
& $spheroPython sphero/hardware.py pulse --arm --address $sprk --out sprk-pulse.jsonl
& $spheroPython sphero/hardware.py pulse --arm --address $bolt --out bolt-pulse.jsonl
```

Open the files under **Robot recording** in the [Sphero twin](../docs/sphero/index.html) served as described above. The JSON Lines log keeps raw sensor fields, host timestamps, requested and sent commands, and a stop record if the SDK call returns. Each output file is created exclusively.

Open the files under **Robot recording** in the [Sphero impact diagnostics](../docs/sphero/impacts.html#hardware) served as described above. The JSON Lines log keeps raw sensor fields, host timestamps, requested and sent commands, and a stop record if the SDK call returns. Each output file is created exclusively.

After measuring direction and drive response, use `controller --arm --address ADDRESS --gain UNITS_PER_MPS --out RUN.jsonl MODULE.mjs`. Set `--heading-zero` if a known device heading other than zero corresponds to the locator's forward axis. The module uses the same `createController()` entry point as the twin. Use independent addresses and output paths for separate controllers. Timing with both robots connected still needs a physical check.

### Hardware port and evidence

- The first locator sample defines the origin. Device right and forward map to arena negative y and positive x. Locator and velocity are converted from cm and cm/s. Heading is converted from counterclockwise radians to clockwise device degrees. Observations use the monotonic host clock at notification delivery.
- The device is asked for a 100 ms stream. The acceleration port uses a difference of two odometry velocities over their measured receipt interval. Raw accelerometer and attitude are included in the log. This acceleration estimate is a scaffold at the same planar port as the twin. Replace it when a gravity-compensated estimate tracks matched starts, stops, and impacts on both bodies with lower error or latency against external tracking.
- The pulse is a handwritten drive scaffold. It gives the roll port a known command at bring-up. A frozen board can take the same port after matching the direction, stop and latency checks from reset. The pulse's conversion of 20 motor units to a nominal 0.1 m/s is provisional. The controller path requires a per-body measured gain.
- Pulse and heading controller runs require explicit arming, cap output at 30 device units and end within a five-second sampling window. The host attempts to stop on normal exit, interruption, stale samples, and failed controller replies. A lost Bluetooth link or blocked SDK call can delay or prevent delivery of the stop.
- With no robot connected, run `python -m unittest sphero.check_hardware` and `node --test sphero/check.mjs`. These exercise the port with an isolated fake transport and replay the existing twin controller through the same cross-process interface.

### Ambient light on BOLT

Use the hardware environment with `python -B -m sphero.light observe --address ADDRESS --out NEW_FILE.jsonl`
for a stationary recording. The same profile accepts the standard pulse
options for an individually authorised roll. It adds the SDK ambient light
group to the standard mask for this invocation. Pandora shows the raw
reading against locator distance in the session replay. Missing or invalid
values stay blank. The original Knock Twice input and control loop are
unchanged. To test illumination independently, keep the shell stationary
and move a shadow across it without touching it.

### Original BOLT

Use the [Knock Twice commissioning path](KNOCK.md) for the archived
50 Hz pilot. The generic deployment host below uses a different cadence.

### BOLT deployment

The [Pandora editor and monitor](../pandora/README.md#frankenbolt) builds direct boards and displays their internal clock, memory and motor requests from a selected deployment log. Its optional worker is `pandora/bolt-controller.mjs`.

Use `python sphero/hardware.py deploy --help` for the direct port. The earlier pulse and speed/heading controller modes are commissioning references. Deployment requires an exact BOLT address, a new output file, explicit arming and a JavaScript module exporting `createController()`. Its callback receives `(sample, frame)` with device `accelerometer`, `attitude`, the previous applied `command` and the existing planar observations. Check odometry with stabilization off before relying on it.

Return `{left, right}` in signed motor units. Positive drives forward, negative reverses and zero switches that motor off. The host rounds and caps each side independently at 30 by default. An explicit `--motor-limit` accepts 1 through 255. The trace records requested and applied values. The board owns balance and steering. There is no speed, yaw or upright correction in the host.

Each session requests no stabilization before the initial motor-off packet. No roll commands or automatic stabilization restoration occur in this mode. The host requests 100 ms telemetry and samples for 0.5 to 5 seconds. It attempts motor-off on exit, including failures. Transport loss can prevent delivery. Verify physical stop behavior and timing in a contained rig before free movement. [Offline checks](../log/2026-12-12/2347-direct-bolt-motor-port-offline-checks.md)

### Body checks and local learning

Start with `observe` after removing the robot from the cradle. It reads
power before streaming. BOLT requires OK voltage state, a positive finite
voltage and a NOT_CHARGING report before the host can arm. Older SPRK+
uses its combined power report. Unknown readings block motion. The host
subscribes to BOLT battery and charger changes on armed runs and checks
for alerts before applying each command. A blocked SDK call or lost link
can still delay or prevent a stop. A logged stop only records a request.
The live BOLT power calls and notification mapping still need commissioning.

The host attempts a local review after disconnecting, including failed
sessions. Use trusted recordings and import the stationary reference first.
Replaying an identical recording retrieves its earlier assessment. Body
identity combines model and address. The name is local and can change.

~~~powershell
python -m sphero.operation review sphero/results/bolt-978b-still-01.jsonl sphero/results/bolt-978b-pulse-01.jsonl
python -m sphero.operation profile
python -m sphero.operation name 925fbb91697444b9 T1
python -m sphero.operation profile T1
python -m pandora ui --bolt-trace sphero/results/bolt-978b-pulse-01.jsonl
~~~

Choose **Watch BOLT** and scrub the recording. Only the terminal host can
arm a session. The monitor can read observation, pulse, heading and direct
logs. It shows recorded power and timing, the next diagnostic and the
available comparison with the rolling twin. The local backlog and body
history share the database selected by `PANDORA_NEEDS_DB`.

A supplied detector asks for two consecutive samples beyond the greater
of 2 mm and four times observed stationary drift. The 2 mm floor is a
provisional instrument setting. Use stationary recordings only for
`observe` baselines. Motion attribution and physical rest still need an
external measurement. The settling estimate uses three consecutive samples
below 10 mm/s following the stop. Effort integrates logged units between
commands. It does not measure electrical power.

For complete isolated pulses the planar twin replays the measured command
duration and observation horizon. The personal speed multiplier uses the
median of earlier eligible response ratios for that body, speed, motor
setting and heading. Only good power, fresh samples, a stop request,
sustained displacement and observed settling can contribute. Check the
prediction errors on later trials before trusting it. It cannot change
motor settings.

### Develop a passive drive observer

~~~powershell
python -m sphero.operation develop sphero/results/bolt-978b-pulse-01.jsonl --out fresh-observer
python -m sphero.operation verify sphero/results/bolt-978b-pulse-01.jsonl fresh-observer
~~~

Development needs the local hive. Verification reuses its recorded answers.
A drive edge asks for evidence of travel. The physical example of an
unanswered drive is paired with an explicitly labelled reference closure.
The hive translates these labels and chooses a component. Typed search
wires it and the scalar compiler checks all 64 short histories and a longer
replay. A successful board is retained as a passive reader for the body.
It never grants motor permission or closes the underlying physical need.
The log contains [the first result](../log/2026-12-14/0000-bolt-operation.md).

Offline checks use `python -m unittest sphero.check_hardware sphero.check_operation`.

