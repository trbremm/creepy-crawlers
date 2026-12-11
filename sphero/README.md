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

The browser shows measured and expected forward speed while you scrub the trace. The expected speed is the twin's unimpeded motor response. The frozen shelf effort cell accumulates misses along the commanded heading. An acceleration spike and a sustained deficit appear separately. Run the fixed passive comparison with `node sphero/check-motion-shortfall.mjs` and pass a new JSON path to retain the traces. The [raw-motor BOLT bench](../docs/bolt/index.html) retains the shelf controller, lag forecast and mechanical work measurements.

For a straight drive in the default presets, all three trials match contact location and pre-impact robot speed. The approach velocity of the target changes the normal closing speed. The sampled acceleration includes motor drive, drag and the contact impulse averaged over the observation interval. It is an arena-frame estimate with optional noise. Target speed, contact normal, true poses, and impulse are stored under `truth` for scoring. Controllers see telemetry only.

The disk model uses generic parameters. It omits shell spin, floor slip, surface-dependent contact duration and proprietary sensor or motor behavior. When the hardware is available, estimate motor lag and drag from unimpeded rolls, then profile the available telemetry and compare stop and impact traces before fitting contact parameters.
