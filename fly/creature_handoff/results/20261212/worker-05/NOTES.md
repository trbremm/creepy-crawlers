# Lantern fly

## Controller

The supplied body retains the frozen 1× lean, level, steady, climb and turn adders. Hunger gates pursuit. Hover uses local velocity damping and integrated heading-frame flow to resist displacement. Pursuit resets that integral and reduces damping. Proportional height feedback targets 0.20 m.

## Visual reader

The visual arm removes the simulator food bearing. The reader subtracts the dark level from 12 columns spaced 30° apart. Signed differences across pulse edges suppress the steady source. A log-Gaussian fit estimates the food direction and angular width. Between edges, the nearest peak and its stronger neighboring column update the direction. The supplied frozen 1× mirror-paired eye runs every sample and provides a gated fallback when no nearby peak is available. The reader goes quiet without a recent pulse. No additional reader was trained.

Head-plane bearings are used directly as an approximation to heading-plane bearings. In the second development run, sampled hungry visual and oracle lateral cue components at 0.8 s differed by 0.0000 and 0.0027 in the two scenes. Both arms ended pursuit at the same sampled times, 1.220 s and 1.302 s. This supported leaving the projection uncompensated. Larger tilts and overlapping light peaks remain potential sources of error.

## Runtime scaffolding

The runner supplies hunger, height, heading-frame flow, timing, retinal rendering and capture detection. The frozen board retains its stabilization inputs and its stock eyes remain disconnected. The pilot has no access to the retina or evaluation mode. State is private to each flight.

## Development

Exact command for all three invocations was `node arena.cjs`.

The first run established successful oracle pursuit and visual capture in both scenes. Its cluttered case showed bearing bias between pulses. The second run used the stronger flank for interpolation and increased pursuit speed. The third verified the final controllers with diagnostic logging removed.

All three runs returned the same pass counts.

| Arm | Hungry | Cluttered hungry | Sated | Safe |
| --- | ---: | ---: | ---: | ---: |
| Oracle | 2/2 | 1/1 | 2/2 | 4/4 |
| Visual | 2/2 | 1/1 | 2/2 | 4/4 |
| Quiet | 0/2 | 0/1 | 2/2 | 4/4 |

Visual-only hungry passes were 2/2. All three invocations exited successfully. Hidden-set qualification remains unverified.

