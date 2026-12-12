# Sphero virtual twin

Run the browser bench from the repository root with `python -m http.server 3000 --directory docs`, then open `/sphero/`. The beetle pushes the simulated ball. Choose a stationary, approaching, or receding target, vary launch speed, heading, or restitution, and scrub the sampled acceleration trace. Export saves the three trials with telemetry and simulator truth.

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

The [compiled sensory experiment](../log/2026-12-11/bolt-compiled-senses.md) replays those sensor fixtures through an exact shelf capacitor and latch to register persistent encoder–inertial disagreement. The report includes the build and verification commands.

The [live BOLT circuit](../log/2026-12-11/bolt-live-brain.md) uses the same shelf parts to govern a frozen motor volume in the twin. Its report covers the packet and raw motor ports, paired trials, and the handwritten policies to replace.

The [BOLT velocity school](../log/2026-12-11/bolt-motion-school.md) independently compares a temporal field and its current-only control against the bounded and legacy observers. The report includes the frozen stress exam, information audits and the remaining slip failure.

The [motion mini-exams](../log/2026-12-11/bolt-motion-mini-exams.md) isolate packet timing, stationary bias, tilt and shell ambiguity with exact controls.

The browser shows measured and expected forward speed while you scrub the trace. The expected speed is the twin's unimpeded motor response. The frozen shelf effort cell accumulates misses along the commanded heading. An acceleration spike and a sustained deficit appear separately. Run the fixed passive comparison with `node sphero/check-motion-shortfall.mjs` and pass a new JSON path to retain the traces. The [BOLT twin run](../docs/bolt/index.html) puts the live memory pilot beside a manually driven sphere. Both use the same floor patch, checkpoint course, physics and motor queue.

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
