# Can an active volume learn what its own movement feels like?

Prediction #328 at dae1cd8f. L148 warns that a copy can teach a shutter.
L216 suggests supplying an own-action path. Reuse 1703 Chronos geometry,
two planes and shared recursive prediction, now with a motor branch and
sensory feedback. Argiope's static address test cannot supply movement.

Predict a better separation with local motor history than without it.
Require spontaneous physical movement before external input, quiet
self-only movement, recognition even at the moving site on the same
tick and correct detection when identical movements are externally
imposed. Compare no copy, cut, rotated, delayed, untrained and full.
Charge all emissions one tick after each contact, including the tail.
Check restarts and feedback. Develop 11, hold 307, 311 and 313.
No hardware.

Development 11. The eight-tick copy was quiet through 32 self pushes
but doubled all 32 externally replayed pushes and reported 32 extras
on a blocked motor. Restrict only the motor history to one tick.
It kept 32/32 with zero extras on playback and stayed quiet when blocked.
Opposite-site taps still produced four extras. Freeze both. Add a limit
case where every motor is blocked and replaced exactly by an external
tap. Expect failure because both input streams then agree with self.

## What moved and what learned

Mendel fixes a 700-site excitable field on the 3D adjacency of the
700-site elastic Voice body. Supplied FitzHugh-Nagumo style local
dynamics, heterogeneous tonic drive and seeded initial conditions start
the activity. Eight outward threshold crossings produce unit impulses
at the same physical contacts used by the examiner. Spring movement
feeds back through two interior planes. No scheduled motor sequence.
This is simulated deformation, with no rolling, navigation or hardware.
The learned detections have no motor vote in this test.

Each predictor starts at zero. Shared recursive least squares learns
from the first 3000 ticks of spontaneous movement alone. No stimulus,
class, event time or target sequence enters fitting. The apparatus
then freezes weights. Supplied readout reports a positive displacement
error above .11. Only the scorer compares against taps one tick earlier.
The short arm sees eight ticks from both planes and the last motor value
at its channel. The long arm keeps eight motor values. The sensory arm
learns without a copy. Tests also cut, rotate or delay the short copy
after fitting or leave weights at zero. No hive in the loop. The linear
reader remains a supplied learning mechanism on volumetric activity.

## Frozen tests

Seeds 307, 311, 313 produced 90, 91 and 88 training flexes. The short
reader made three training detections per seed. Its learned motor
coefficient ranged from .2525 to .2528. Each 1152-tick self continuation
had 32 movements across all eight sites. Cutting feedback changed motor
timing on every seed, as did adding independent contacts. Self-only
movement reached peak absolute sampled displacements .930 to 1.027.

| Intervention | External taps | Short hits | Short extras | Long extras |
|---|---:|---:|---:|---:|
| Self |0|0|0|0|
| Identical external playback with motors quiet |96|96|0|96|
| Motors blocked |0|0|0|96|
| Feedback cut |0|0|0|0|
| Independent taps |75|75|0|72|
| Concurrent same site |96|96|0|192|
| Concurrent same site at .7 |96|96|0|96|
| Concurrent opposite site |96|96|12|99|
| Blocked motor replaced exactly |96|0|0|0|

The concurrent intervention adds a tap after the field fires, before
the physical step. All arms observe identical motion within each trial.
Self-only extras were 96 apiece for sensory alone and copy cut, rotation
or delay, and 750 without learning. External playback matched all 16
displacements at every tick and left sensory-only detections unchanged.
The paired result rules out blanket suppression during a command.

In the last row the motor command remains present. Only its mechanical
effect is replaced. Commands, frames and detections matched self exactly.
No reader of those inputs could tell which caused the motion. Test a
separate measurement of actual actuator force next. Opposite-site
extras split 0, 6, 6 and remain unresolved. The fixed actuator response,
regular rhythms, clean sensors and one geometry limit transfer. No
general self recognition, independent replication or promotion claimed.

## Reproduce

    python -B -m pandora.reafference --held --out replay.json
    python -B -m unittest pandora.test_reafference pandora.test_embryo pandora.test_chronos pandora.test_chronos_score pandora.test_chronos_worlds

Compare replay.json to fusion/reafference/held.json. Omit --held for
development 11. The harness checks separate-process restart at tick
513, including physical state, contacts and movement. A separate seed
419 checks learning across restart. Nineteen tests passed plus Pandora
growth checks. GPT assisted design and code. Execution was local.
