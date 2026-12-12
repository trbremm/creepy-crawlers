# Spatial biped foundation

## Human morphology

Select the articulated human with `SpatialBody(morphology='human')`. It has a free pelvis and 29 driven hinge axes. The lower spine, upper spine and neck each pitch, roll and yaw. Each hip and shoulder has three intersecting axes, each knee and elbow has one flexion axis, and each ankle pitches and rolls. The wrists and fingers are fixed to the forearms. The head carries the vestibular site.

| Neutral measurement | Value |
| --- | ---: |
| Crown height | 1.750 m |
| Hip, knee and ankle heights | 0.92750, 0.49875, 0.06825 m |
| Shoulder height | 1.43150 m |
| Shoulder to elbow, elbow to wrist, wrist to fingertips | 0.3255, 0.2555, 0.1890 m |
| Total mass | 70.000 kg |

The dimensions and grouped masses come from `HU` in the [planar human profile](world.py#L35), introduced in `19c734ccf` and attributed there to David A. Winter's body-segment tables in *Biomechanics and Motor Control of Human Movement*. The profile records the coefficients without an edition or table number. The XML assigns the 34.79 kg trunk to pelvis, abdomen and chest, and each 3.50 kg arm to upper arm, forearm and hand. Those internal splits, segment shapes, inertias, damping and joint limits are modeling choices. The spine and neck use rigid segments, the shoulders have no separate scapular motion, and the feet use rigid box soles. Body geometry can collide with the floor. Self-collision is disabled.

Joint signs are specific to the morphology. Human hip pitch uses positive forward flexion with a range of −25° to 120°. Elbows flex from 0° to 150° and knees flex toward negative angles. Limb roll and yaw axes reflect with the body, so the same side-relative command gives mirrored movement. Trunk and neck roll and yaw commands change sign under reflection. The existing `drive()`, `angles()`, `velocities()` and sensor methods use the selected model's joint names. The diagnostic reads motor force and generalized applied plus constraint torque through each named joint's MuJoCo address.

### Anatomy checks and replay

Run `python biped/human_spatial_demo.py` from the repository root. Against the [prediction](../log/2026-12-12/0608-prediction-for-the-human-spatial-biped-anatomy.md), the compiled model has both neutral sole contacts, moves both knees forward at +60° hip pitch, and puts both wrists level with their elbows at +90° elbow flexion. All 87 matched +5 N m pulses increased the commanded joint's velocity relative to its zero-drive twin across three seeded starts (11, 29 and 47). The isolated load fixture recovered −2 N m at all 29 named joints. A reflected compound pose matched all 23 landmarks with zero position residual. These tests cover isolated actuation and prescribed geometry. The first-lift fixture below extends these checks to brief standing and weight transfer.

The replay is generated with `python biped/human_spatial_demo.py --out human-spatial-replay.json`, using a fresh path. It records MuJoCo forward kinematics for four prescribed sweeps of 25 frames, each with 23 world-space landmarks in metres. The driver sets joint angles and, for the hip hinge, pelvis pitch before calling `mj_forward`. The pelvis translation stays fixed. The resulting 47,257 bytes matched the browser draft byte for byte with Python 3.13.5, MuJoCo 3.3.7 and NumPy 2.5.4. SHA-256 `0f92a93d62c6621d9965848b5d0b24572d7dd819b7727c72776adaf7c8c2d1e8`.

### First lift on the free pelvis

The [human controller interface](HUMAN_WALK.md) and
`python biped/human_walk_probe.py` expose the first-lift diagnostic. Across
three initial velocity perturbations and their mirrors, the joint servo
retained both contacts at 200 ms. Touch authorized all six lifts before
weight transfer and none cleared the floor. The gait fixture never loaded
the opposite sole past 0.679 body weights, below the 0.75 authorization
threshold. The [live and replay results](../log/2026-12-12/0627-first-human-biped-lift-stalls-at-weight-transfer.md)
record where the transfer stopped and what the load-history comparison
still needs.

### Terrain cue fixtures

Run `python biped/terrain_cue_probe.py` from the repository root. Add
`--out PATH` for a new JSON result file. The probe checks flat parity,
real ramp and tread contacts in both directions, and matched passive
approaches to flat ground and a 45 mm edge. The local signals coincide
until contact. First impact distinguishes front normal load from sole-up
support load. The signed incline check uses a diagnostic gravity reference.
See the [results and evidence limits](../log/2026-12-12/0635-spatial-soles-distinguish-loaded-slope-and-edge-impact.md).

### Turn cue and yaw geometry

`python biped/human_turn_probe.py --out PATH` measures prescribed yaw poses and replays ideal head-frame goal rays through `human_turn.py`. Use a fresh report path. At neutral pitch and roll, hip yaw turns that foot, upper-spine yaw turns the head and chest, and free pelvis yaw turns both feet and the trunk together. There is no ankle yaw motor.

In the replay the geometric reaction uses spine and neck joint angles to resolve the head ray in the pelvis frame. One sagittal seam flips the signed bearing and turn wish. Two seams restore them. Physical reflection does the same as one seam while swapping limbs and preserving sagittal geometry. All 144 comparisons passed across three seeded compound poses. A separate head swivel put the raw cue 12° right while the corrected cue was 8° left. See the [experiment](../log/2026-12-12/0626-human-turn-wish-follows-the-pelvis-relative.md) and [raw replay](results/human_turn_reference_20261212.json).

The ideal ray and the need-times-lateral projection are reference scaffolds for a sensed head-frame bearing and a turn reaction. The optional heading bridge takes a caller-supplied diagnostic world heading and sends an absolute angle in radians to the gait port. The first-lift core at `6050ba44` reserves heading but has no heading consumer or recurring gait. No foot-placement command or live turning is exercised here.

## Foundation benchmark

`SpatialBody()` selects the 18-actuator benchmark used in the original spatial standing and body-map experiments. It has a free pelvis, two three-axis spine joints, three-axis hips, knees and two-axis ankles. `SpatialBody.drive()` accepts a dictionary of joint torques in N m. `angles()`, `velocities()` and `contacts()` expose local measurements. The walking controller in `world.py` uses its own planar model.

Run `python biped/spatial_probe.py` from the repository root. The probe checks isolated actuator direction and initial contacts, then compares passive standing against a hand-written neutral joint servo. It writes a new results file and refuses to overwrite an existing one; choose a fresh filename before rerunning. The first run and its limits are in [the lab note](../log/2026-12-11/2135-spatial-biped-body-and-actuator-checks.md).

The body is an early integration platform: it has no arms, only the soles collide, and its mass distribution, joint limits and contact behavior are approximations. The probe does not establish stable standing, walking or steering. The existing planar controller assumes different degrees of freedom and positional indices and cannot control this body without an adapter and a new balance layer.

The head contains an ideal MuJoCo gyro and accelerometer. `vestibular()` returns head-frame angular velocity and specific force; it does not report absolute orientation, and specific force combines gravity with acceleration. `body_map.py` relays 18 joint angles and six vestibular components into independently stateful field volumes. Its names, scales and clipping are fixed ports. It is an initial sensory map, with no anatomical connections or inferred 3-D pose yet. `python biped/body_map_probe.py` validates physical sensor fixtures and screens the relays; choose a fresh output filename before rerunning. See [sensor and map results](../log/2026-12-11/2140-vestibular-sensor-and-relay-volume-body-map.md).

A matched head-centric replay tested whether the existing relay map retains the cue distinguishing rotation from translation with the same accelerometer history. Clean rotation differences were mostly gone 0.6 seconds after the movement; missing gyro or a deliberately matching time-varying bias made the histories identical. This was an isolated frozen-part replay, not an estimator school or a live-body test. See [the experiment](../log/2026-12-11/2151-tilt-acceleration-ambiguity-in-relay-volumes.md).

A first temporal gyro and validity school did not pass: known-sample tilt errors were near a zero-prediction baseline, and most models failed to mark missing history unknown. The initial reset-control timing was corrected and the original results retained. This is an isolated generated replay, not live balance. See [the corrected results](../log/2026-12-11/2202-corrected-vestibular-pilot-results.md).

Frozen two-way relay counters retained bounded, discrete signed rotation events at 1x–3x in isolated replays. A hand-coded fractional remainder preserved slow gyro increments that per-sample rounding lost, but its non-volume state is only a diagnostic; fast bursts exceeded the one-event clock. See the [counter](../log/2026-12-11/2208-two-way-relay-holds-bounded-rotation-events.md) and [encoder](../log/2026-12-11/2209-fractional-gyro-events-need-retained-remainder.md) experiments.

A teacher-forced fractional-remainder volume pilot missed its bar in all three seeds at all tested densities. It has not been joined to the counter; the hand-coded remainder remains diagnostic scaffolding. See [the school result](../log/2026-12-11/2211-fractional-residual-volume-misses-pilot-bar.md).

Optional 18-channel joint angular-velocity relay inputs now expose a cue that separates head rotation due to the spine from rotation due to the pelvis in isolated yaw snapshots. Direction passed all pairs in the first screen, but magnitude missed the accuracy bar. A separate scalar reference tuned its output multiplier online and improved mean error, though two 1x/2x placements still missed the strict bar. That adapting scalar is not yet a volume and has not been tested on the moving body. See [the sensory test](../log/2026-12-11/2223-joint-velocity-volume-preserves-sign-but-amplifies.md) and [online tuning](../log/2026-12-11/2226-online-proprioceptive-port-tuning-narrows-error.md).

A pointwise plastic-link version of the rate port passed the held-input screen at all tested densities. In prescribed moving-spine trajectories, online tuning also reduced post-change error in all nine checkpoint-by-trace comparisons against a previously tuned, then frozen arm. The body did not receive its output, and the known calibration rate, error and gate are still scaffolds. See [the plastic-link screen](../log/2026-12-11/2231-plastic-relay-links-tune-proprioceptive-output.md) and [moving replay](../log/2026-12-11/2232-moving-spine-replay-benefits-from-plastic-port.md).

A local-link self-normalization probe needs no separate comparator or target rate, but currently assumes each link can observe an isolated receiving contact. Under that idealized assumption it repaired visible attenuation; it could not detect loss after the observed contact. The actual field port pools activity, so this is not yet a demonstrated volume property. See [the experiment](../log/2026-12-11/2240-local-link-repair-depends-on-sensed-endpoints.md).

A follow-up used actual pooled receiving-neuron activity in a two-relay point cloud. The local rule reduced the effect of link attenuation on average, but also altered the intact circuit beyond its tolerance in most settings; it is not ready for the body. See [the pooled-receiver test](../log/2026-12-11/2245-pooled-receiver-plasticity-repairs-some-loss.md).
