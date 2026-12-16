# Frankenbolt infers velocity from acceleration

[Prediction](../log/2026-12-16/0000-inertial-lobes.md) · [Earlier direct-velocity comparison](../frankenbolt-lobes/README.md) · [New measurements](results.json) · [Five more seeds](followup/results.json)

![Inferred velocity and free movement](paths.png)

## What changed

The two arrangements that previously finished within half a millimetre of the lower-left corner in 16 of 16 noisy trials now finished there in zero. Nine of the 16 still came within 0.5 mm during the run. Nearest finish was 2.98 mm. Count the center's distance to (36,36) mm in this box. The two arrangements give the estimate to just one lobe, or route its x and y components to different lobes. Each had eight paired noise seeds. The earlier conclusion that the wiring reliably parks the ball in this corner depends on direct velocity sensing.

For seed 11, splitting axes took the ball into the lower-left corner and then up the wall to the upper left. Both lobes receiving opposite estimates still largely cancelled, giving 12–16 mm of travel in 30 seconds. The disconnected and acceleration-only controls reproduced their earlier paths exactly.

## What supplies the estimate

The [reader](../mendel/inertial_lobes.py) reuses the 256-piece genome. Both lobes use one shared [inertial field](../volumes/inertial_lobes.mjs) on the founder's 48-site, 107-bond layout. Only acceleration enters the brain. Each 20 ms interval contributes signed increments at the two input faces. The [spring cloud exchange](../volumes/lobes.mjs) redistributes each channel without clearance. The readout sums its sites. This is a new application of the existing numerical update. The shelf's discrete drive counter takes events and the ruler covers a recent window. Neither was used as a continuous velocity estimator.

The conserved total is algebraically equivalent to summing acceleration times interval. Spatial redistribution is unnecessary for that sum. This is a designed operation with no learned correction. The twin starts from rest and supplies interval-average acceleration in arena coordinates, including impacts. The time-zero sample covers no interval. No hidden resets at walls. The twin generates the same unused velocity noise draws to keep acceleration noise paired. Its ground truth is logged separately for scoring. A real accelerometer would require a body-frame transform, gravity handling and bias control.

The independent cumulative-sum check matched within 1e-12 m/s. Without noise the maximum velocity error was below 3e-14 mm/s. With noise of 0.01 m/s² per axis, the root mean square vector errors for seeds 11, 29 and 47 were 8.92, 5.42 and 9.95 mm/s. Within a seed, estimates in every wiring accumulated the same error relative to their own true motion. The noise model at the lobes has changed, so the comparison cannot separate losing direct velocity from accumulating noise.

## Checks and replay

A pulse survived 100 quiet ticks, opposite acceleration cancelled it, and fresh tissue yielded zero. Reflection twice plus a 10,000-fold change to unused velocity noise preserved the path. Switching lobe sides preserved motor and body traces. Mid-run JSON restart restored the estimate and both lobes, checked against 12 uninterrupted ticks and their full state. The body continued. No physical roll or hive calls. No claim of learning.

Run from the root with Python, NumPy and Node 22. Existing saved trials are compared on replay.

    python -m pandora verify frankenbolt-inertial
    python -m pandora.inertial_corner
    python -m pandora.lobe_paths --inertial

New Pandora growth under --body Frankenbolt --test lobes uses the corrected route. Use --reference for the earlier direct-velocity experiment. Archived physical and serial adapters have not been changed. Compressed rows use [these columns](request.json). Estimate, acceleration and truth precede each step. Position follows the step. Contact counts include repeated solver contacts at a wall.
