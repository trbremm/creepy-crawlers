# Lantern fly

## Controller

The supplied body and frozen five-adder board remain in use, including lean, level, steady, climb and turn. The pilot gates pursuit on hunger and a valid bearing. It uses full forward gain and 0.85 lateral gain. During hover it integrates heading-frame flow as an approximate displacement and applies velocity damping. Proportional-integral height feedback targets 0.20 m.

## Vision and removed input

The visual arm replaces the simulator food bearing with a geometric reader of the twelve horizontal columns at 30-degree intervals. Signed brightness differences isolate pulse transitions and suppress steady illumination. Their first circular moment gives the bearing, with sign correction for falling edges. Between pulses, spatial and temporal brightness gradients estimate angular motion. The estimate expires after 0.2 seconds without a pulse.

The reader uses the permitted column geometry directly. It does not use makeEye or additional trained parameters. It treats the head-plane bearing as an approximation to heading-plane bearing. Both public visual flights captured successfully, so this approximation was sufficient in those cases. The reported results do not isolate angular error.

Remaining runtime scaffolds are the supplied retina, hunger signal, height, heading-frame flow, timestep, body dynamics and frozen board feedback. The pilot receives no retina or mode flag. Neither controller reads scene parameters or simulator state.

## Development

Exact command for all three invocations was `node arena.cjs`.

1. Tested hunger-gated pursuit with a held pulse-edge bearing and 0.85 pursuit gain.
2. Added between-pulse angular tracking to reduce steering delay during turns.
3. Increased forward gain to 1.0 while retaining lateral gain and angular tracking. This is the submitted version.

The two development cases exercised opposite sides, different pulse timing and contrast, lateral disturbances, and one steady distractor. All three invocations produced identical aggregate results.

| Arm | Hungry | Cluttered hungry | Sated | Safe |
|---|---:|---:|---:|---:|
| Oracle | 2/2 | 1/1 | 2/2 | 4/4 |
| Visual | 2/2 | 1/1 | 2/2 | 4/4 |
| Quiet | 0/2 | 0/1 | 2/2 | 4/4 |

Visual-only hungry passes were 2/2 on every invocation. The hidden twelve-case qualification set was not evaluated.

