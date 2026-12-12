# Human walk controller interface

`HumanWalkPolicy` in `biped/human_walk.py` is stateful. Call `reset()` for every
new body or episode. Then call
`policy(body, desired_forward_speed_mps, desired_heading_rad, terrain=None)`
once before each physics step and pass its torque dictionary directly to
`body.drive()`. Allow the physics integrator to advance with `body.step()`.
The human morphology has 29 driven joints and a free pelvis.

Speed is in m/s along the commanded heading. Heading is absolute in the
world's horizontal plane, measured counterclockwise from +X toward +Y in radians.
Torque values are in N m and keys are the human joint names.

Optional `TerrainObservation` samples are sparse surface points in a horizontal,
pelvis-origin frame whose axes follow the current body heading. +X is forward,
+Y is left and +Z is world up. Each `TerrainSample` supplies forward and left
offsets and a surface height relative to that origin, in metres, with its own
`valid` flag. Ignore invalid samples. `None` also means unavailable. Acquire
and align these samples outside the policy. There is no absolute terrain map
input.

The current policy is a **first-lift diagnostic**. Its named `lift_urge` readout
is the amplitude at the reaction port (0 or 1). It can command one short lift
on the requested side after a diagnostic weight-transfer attempt. Terrain and
heading inputs reserve the controller interface for independent fixtures. The
diagnostic does not track a speed or heading or loop through a gait.

Use `python biped/human_walk_probe.py --out PATH` from the repository root.
It prints and optionally saves a single report with the input replay,
free-body trials and paired controls. Use a fresh output path.
