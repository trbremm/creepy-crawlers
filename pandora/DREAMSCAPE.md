# Dreamscape

## Quill prepares for a future need

~~~powershell
python -m pandora grow "Prepare before hunger" --body InkCritters --test quill_anticipation --out spawn/local/forecast
python -m pandora verify spawn/local/forecast
~~~

Compare the same ear in the two pupils in results.json. The first test's
live action trace begins at warmth. In the first world the left chirp
starts a search on tick five. In the mirror the same chirp leaves Quill
at warmth. Try the erased trace or muted gland control in the same record.
The [school log](../log/2026-12-18/1934-quill-anticipation.md) explains
the lane and how to interpret the food and threat trials.

## Quill's choice school

Run the Ink Critters guest in a fresh private directory. No waking memories
are read. The guest uses a two-action lane over Dreamscape terrain.

~~~powershell
python -m pandora grow "Practice holding and switching" --body InkCritters --test quill_school --out spawn/local/my-quill
python -m pandora verify spawn/local/my-quill
~~~

Open results.json. Compare hive.lessons with reversal.lessons for either
twin. Each lesson records the planner's path and both choices. A null
turned value means Quill kept walking toward food. Only two learned eye
contacts carry between trials. Swap them in a disposable probe with
pandora.quill_school.room or inspect tests.swap. The browser toy retains
its original controller. See the [experiment](../log/2026-12-18/1915-quill-school.md).

## Dream DNA for one brain

Give Pandora the name of a rolling individual. It grows the existing Mendel
board and designs a practice world for a private copy. Try one lesson, check
the result from a cold start, then continue the same individual overnight.

~~~powershell
python -m pandora dream yang spawn/local/my-yang --seed 6141
python -m pandora dream yang spawn/local/my-yang --seed 6141 --verify
python -m pandora dream yang spawn/local/my-yang --seed 6141 --hours 8
~~~

To start from one member of a saved Dreamscape population, use a **new**
destination. For example, after the two shared rounds described below, run

~~~powershell
python -m pandora dream lumen_peer spawn/local/solo --from spawn/local/trio/latest.json --seed 6141
python -m pandora dream lumen_peer spawn/local/solo --seed 6141 --rounds 2
~~~

The source stays unchanged. Each lesson resets the physical body at rest.
Memory and clock carry over. The individual dreams alone, with dark IR and
no peer or telemetry link. Board identity, seed and selection mode must
match on resume. Ordinary Dreamscape saves lack a board hash. Use the same
genome revision and a completed room. The worker checks restoration.
Use --help for the supported rolling boards. The special growing readers,
pillbugs and krakens retain their original Dreamscape routes.

Read Dreamscape.md inside the run folder. Each dna-NNNNN.json records the
seed, parent tissue digest, planner question, candidate recipes, actual exposure,
scores, choice and independent test. latest.json keeps the last start and
finish for verification. Keep these files private. STOP, RUNNING and the
battery pause operate at lesson boundaries. A timed run finishes its current
lesson. Use --fixed in a separate folder to force the full lesson while
running the same comparisons.

### Growing the research genome

The normal local timeline build (python -m pandora ship build or
python docs/tools/site.py build) also refreshes the
[research genome](../docs/argiope/dream-genome.json). A check reports
a stale file without rewriting it. Commit the generated genome alongside
the timeline. No background service or separate generation step is needed.
Edits become available to runs in that checkout when the build writes the
genome. An older checkout continues using its own code and data.

The [reader](dream_genome.py) matches names and topics in public Journal
paragraphs, painted stops and shipped rolling studies. The key combines
a source anchor, brain family and cue. Each gene carries an evidence digest.
A generation records the previous head and retired genes. Rebuilding the
same inputs adds nothing. The history is part of the tracked file, so keep
it when rebuilding. Unrelated material can change the timeline digest
without adding an active question. The reader ignores instructions and
does not decide whether a result was positive or negative.

At each lesson boundary Pandora rotates through matching questions, with
brain-specific ones before general ones. A fourth practice copy tests the
question on terrain shifted using the individual's earlier measurements.
Relief, grip and light isolate one factor. Corner starts at a wall junction
on relief. Forecast combines relief and mixed grip. These mappings are
supplied hypotheses. No public text, assessment or action enters the brain.
The same exposure and two-screen rules apply. Try --no-research to restore
the three candidates. The stored question takes precedence during --verify,
including for older reports with no research proposal.

Seven further rooms bring the vocabulary to twelve. Crosswind changes
direction continuously. Gusts alternate with calm. Drag adds resistance
everywhere, while patches alternate clear and resistant ground. Blackout
removes the lamp for six seconds. Reversal sends it back over the same
path. Pressure pushes the ball toward a wall for six seconds and releases
it. Contact followed by release does not establish escape.

Pandora counts actual exposure outside the brain. For example, a stationary
ball cannot qualify for patches, and a moving ball must sample both surfaces.
A report records the two counts for the new condition. To try a particular
fourth lesson for this invocation, use a fresh folder and run

```sh
python -m pandora dream yang spawn/local/wall --challenge pressure --seed 6141
python -m pandora dream yang spawn/local/wall --seed 6141 --verify
```

This chooses the question. Selection still decides which memory survives.
Omit the flag to resume timeline rotation. Run
`python -m pandora.dream_challenges` for the matched Yang comparison
without saving creature state. See the [challenge results](../log/2026-12-19/1251-dream-challenges.md).

[First comparison and limitations](../log/2026-12-19/1229-dream-genome.md)

### How the choice works

1. Give the same brain a full lesson and a level nursery on separate copies.
   The [recursive school](../frankenbolt-aurora/SCHOOL.md) uses places and
   powered stalls to propose a third combination. Its nine hypotheses and
   cutoffs are supplied. A disagreement suggests a question, not a diagnosis.
2. Dream DNA describes relief, patchy grip, moving light, start and two
   translations. The variation shifts terrain from the last selected offset
   using this individual's coverage and stalls. Above 12 stalls it starts in
   a corner. If no slipping occurred, put a low-grip patch at the start.
   Check actual slope, slip and light variation. These are physical exposure
   checks. They do not prove the animal interpreted the cues.
3. Each practice lasts 180 steps with its native rest if available. Compare
   disposable copies on **two** shifted 60-step futures. For an Aster forecast
   port, the full lesson's copy drives a common packet tape for each future.
   Lower RMS wins. Otherwise let each move freely. Count distinct 16 mm cells,
   breaking ties by fewer powered steps under 0.4 mm. These comparisons
   measure mobility and include passive drift. No score enters the animal.
4. Only an exposed alternative beating full on both screens can replace it.
   The first screen ranks qualifiers, with nursery first on a tie. Otherwise
   retain full, even if it missed a factor. Carry only the selected practice
   state. A third fresh shift checks the decision after selection. No test
   state trains the animal. This is a bounded local search over simulated
   experiences. It leaves brain genomes and internal sleep rules alone.

[Initial failures, controls and measurements](../log/2026-12-18/0902-dream-dna.md)

## Original population rotation

For the separate offline [recursive school](../frankenbolt-aurora/SCHOOL.md), the hive selects a room between lessons.

The regular overnight rotation has twelve simulated individuals. No connection to
the robots, live console memories, model services or hive. From the repository
root with the lab Python environment and Node 22.17:

~~~powershell
python -m pandora.dreamscape spawn/local/night --hours 8
~~~

For [Aurora](../frankenbolt-aurora/README.md) alone use `--aurora`.
Add `--lumen` for two independent boxes, or `--terrain` for relief.
The pair has no peer or telemetry link.

Use a fresh folder for a new population. The same folder continues from the
last complete round for the requested additional hours. Use the same code
and seed (default 171217). For a short run use --rounds 2. Open Dreamscape.md
in that folder for the running report. Create an empty STOP file there to
stop between rounds. Remove STOP before continuing. RUNNING holds the PID.
After an abrupt shutdown check the PID is gone before removing a stale lock.
On Windows the process requests system wakefulness while running, allows
screen sleep and stops at a round boundary on battery. Leave the lid open.
One worker starts at most once a minute in timed runs. A round already
running at the deadline can finish.

## Yang's two-phase rest

To compare the cycle with no rest, uniform replay and priority replay,
run `python -m pandora.dreamscape_yang_fixed`. Each still-room checkpoint
faces the same 180 future packets in each arm. The no-rest copy drives the
reference path. The cycle increased whole-room forecast error on all six
sand and crosswind streams in the [integration test](../log/2026-12-18/0809-yang-replay.md).

Paired Yang has a separate genome and a 64-transition window. Run
`python -m pandora grow "Do that, and add that as a regular part of Dreamscape" --body Frankenbolt --test yang_dream --out fresh-cycle`
and `python -m pandora.yang_dream_shift fresh-cycle`. The default starts
a new brain. To reproduce a paired history, set `YANG_DREAM_CHECKPOINT`
to a validated local Yang thump checkpoint before both commands and
verification. The request records the start type and state digest.
Keep that file and the paired records private. No device is needed.

The regular roster now gives Yang one rest after each 180-sample room.
No flag is needed. Look for **sleep cycle** on Yang's line in the input
and memory check. **Deep** rehearses four evenly spaced moments from
the current room after reserving the four largest motion prediction
misses. **REM-like** then rehearses those four misses. These names
describe replay order. The simulator schedules rest and Yang selects
the experiences. He learns without rolling or advancing his sensor clock.

The checkpoint carries the prediction weights and cycle count. Under
Yang's latest audit, `cycle.deep` and `cycle.rem` show the selected ticks.
Resuming a pre-cycle sensor run starts the counter at the next complete
room. Archived planar runs keep the original behaviour. Growth and
three-Lumen rosters have no Yang. No physical device is involved.

Run `python -m unittest pandora.test_dreamscape_yang` for paired rooms
with and without rehearsal. Moving farther can also reflect wind or
slip. [The first comparison](../log/2026-12-18/0011-dreamscape-cycle.md)
found mixed effects on stalls and prediction.

## Checking senses and memory

Add `--lumen` to include Lumen in the regular rotation. Start a fresh folder
for the new sensor checks. Archived planar runs keep the old rolling inputs.
The report names quiet stores and separates replay from changed values.

* The twin supplies velocity and planar acceleration. Light comes from the
  room and delivered roll from the rounded command. The adapter computes
  speed, acceleration in g with a level 1 g vertical axis, and no-slip
  shell rotation in degrees per second with zero yaw. Without --telemetry, infrared is dark in
  each separate box. Lumen gets his own emission feedback. No peer messages,
  power, pose, physical impacts or hidden coordinates are supplied.
* Pillbugs get scent, cover, contact, gradient, tips, whiskers, energy,
  need, curl, displacement, speed, tilt, turn, rolling state and acceleration.
  Krakens get eyes, skin and grip by arm, energy and statocyst feedback.
* Lumen carries the original genome from c4f6483d. After each room he
  replays his archive and consolidates his map. The recoil trace survives.
  The vertical fixture enables paired light and motion observations.
  It cannot teach real terrain height.

Run the bounded regression in a new directory. Keep the two local checkpoints
private. Only the [aggregate](dreamscape_health.json) belongs in source control.

~~~powershell
node --test pandora/test_dreamscape_health.mjs volumes/test_dreamscape_sleep.mjs
python -m pandora.dreamscape_audit spawn/local/check/standard-1
python -m pandora.dreamscape_audit spawn/local/check/growing-1 --growing
python -m pandora.dreamscape_audit spawn/local/check/standard-1 --reads
python -m pandora.dreamscape_audit spawn/local/check/growing-1 --growing --reads
python -m pandora.dreamscape_audit spawn/local/check --summary
~~~

Each list follows six consecutive rooms from seed 171217. The restart check
repeats room two. `changedRooms` counts rooms with a different end value.
Each probe replaces one bank with its fresh value on a copy after room six.
Over 16 identical synthetic packets per pair, `read` counts differences in
selected diagnostics, `raw` in motion intent and `roll` in rounded commands.
Lumen also gets a test message and repeated stop. `replayChanged` compares
episode selections at the next rest. A separate vertical control compares
a level platform with sinusoidal motion at 1 Hz and 3 mm peak.
These probes establish sensitivity only. See the [run log](../log/2026-12-17/1630-dreamscape-senses.md).

## What survives

* Aster, Glands, Timing, Resonance, two Asters at compliance 0.4 and 6.4
  (soft and firm are roster IDs), Yang and Yin carry their own full ring and
  volume checkpoints, pose, velocity, last observation, clock and applied roll.
  Each 18-second round changes the rolling twin parameters and cycles through
  still air, sand, crosswind, rough patches, gusts and a moving light. Each
  receives the same schedule in its own box. The first seven expose forecast
  residuals and writes. Yin uses Effort and has no matching error readout.
* Two grown pillbugs use frozen board 1 at densities 8 and 32. Each carries
  its own cost and stone memory through smooth, mixed, gravel, hills, ramp and
  stones courses. The world seed changes each trip. Trials end at shelter or
  90 simulated seconds.
* Plain and mirrored krakens hunt for 18 seconds in independently instantiated
  copies of the same seeded water world. Only the funnel belief survives.
  After calibration these hunts test reuse. They need not teach anything new.

The guest lanes reuse the existing hybrid models including their supplied
reflexes and readouts. They are comparisons, not evidence for new volumetric
capabilities. No cross-species interaction, score feedback or genome selection.
The baseline is Aster's own uncorrected forecast on the same observations.
A difference does not establish improved behaviour or transfer.

## Check the night

Round files hold measurements. latest.json is replaced atomically after
each complete round. Separate snapshots remain after round 1 and every 60
rounds. For example, after two rounds:

~~~powershell
python -m pandora.check_dreamscape spawn/local/night 1
python -m pandora.check_dreamscape spawn/local/night 2
~~~

The first compares birth measurements and saved states. The second restores
the first snapshot and checks the next measurements. Later, try 61 or 121.
For a different set of starting conditions run with --seed 171218 in a new
folder. Keep the individual states and reports local.

## Growing memory

To add a second group alongside the standard population, use a separate
directory and the same starting seed. Compare by round number, not wall time.

~~~powershell
python -m pandora.dreamscape spawn/local/growth --growing --hours 8
python -m pandora.test_dreamscape
~~~

This runs three additional Frankenbolts. Mendel validates each parent and
changes only the trace capacity. Existing arrays grow as the volume writes,
up to 131,072 entries per individual for this experiment. At one round per
minute eight hours needs at most 86,399. On a longer continuation the runner
stops before the next full round would exceed the budget. Reuse --growing
when resuming. Each group has its own report, STOP file and snapshots.

Survival and Turtles used to stop at 512 combined entries. Resonance kept
separate windows of 512 pending writes and 512 history entries. The original
Resonance remains in the standard population. In the growing group, every
write must be accounted for after each round. The report counts unresolved
writes and their returned consequences separately. A returned write becomes
a compact record of strength and credit (age and credit for Resonance).
This is the creature's native memory, not a recording of its entire life.
Replay and checkpoint costs can increase as the history grows.

## Sleep and wake

Start from the three-reader growth checkpoint. This experiment schedules
sleep between 18-second waking periods. During the pause the volume folds
completed returns into a summary. Pending writes, physical state and the
rest of the brain are kept intact. No simulated time passes. The live
volume reads its own summary, learns from new returns and drives the body.
The scheduler never chooses a movement. There is no physical robot access.

To run the paired comparison, choose a fresh destination. The uncompressed
controls take several minutes. The other commands use read-only copies.

~~~powershell
python -m pandora.dreamscape_sleep spawn/local/growth/latest.json spawn/local/nap
python -m pandora.dreamscape_sleep_cut spawn/local/nap/sleep-0.json
python -m pandora.dreamscape_siblings spawn/local/growth/latest.json
python -m pandora.dreamscape_effort spawn/local/night
~~~

To continue just the sleepers, here is a six-room day starting from the
last compact checkpoint. Change the seed for a different day. Each run
starts the room sequence on still ground. Use a fresh folder each time.

~~~powershell
python -m pandora.dreamscape_sleep spawn/local/nap/sleep-3.json spawn/local/day --cycles 6 --seed 202700
~~~

Each sleep-N.json can resume in --cycles mode. In the paired comparison
sleep-report.json records forecasts and command differences. In cycles
mode each file includes the preceding waking measurements under previous.
Keep the source if you want to recover individual completed events. These
summaries retain the information used by a particular reader, and cannot
reconstruct the original sequence.

Resonance groups by delay on a 100 ms grid. Survival and Turtles group
log strength in intervals of width 1/64 and approximate their Gaussian
reader using moments through order four. A change to the clock or kernel
requires testing again. Sleep is externally scheduled. No claim that a
creature decides to sleep or that behaviour stays identical indefinitely.

## Terrain and the level control

Use a fresh folder. Keep --terrain on resume. Omitting it retains the
original level physics. The rolling guests use relief throughout all six
rooms. Pillbugs and krakens keep their own land and water environments.

~~~powershell
python -m pandora.dreamscape spawn/local/ridges --terrain --lumen --rounds 6
python -m pandora.check_dreamscape spawn/local/ridges 1
~~~

[Physics](dreamscape_terrain.mjs) uses the spatial twin's local slope
and the planar twin's swept walls. Two shallow waves set the height of
the centre path. At 5 ms intervals a motor torque drives the shell.
Contact impulses act oppositely on shell and body, with solid-sphere
inertia and friction coefficients .32 and .003 on the slippery patches.
Gravity acts downhill. The normal load uses local slope and neglects
curvature. The shell can slip. A frictionless wall changes translation,
and the next ground impulse couples spin to the changed velocity.
At 10 Hz the adapter reports the change in tangent velocity including
vertical motion, plus gravity, in g and shell angular velocity in degrees
per second. Both use world-aligned axes. No shell orientation sensor,
airborne dynamics, deformable ground or calibrated hardware shocks.
Contact counts are solver events, including repeated wall pressure.

The brain receives velocity, speed, planar acceleration, accelerometer,
gyroscope, local light, dark IR, applied roll, ring reads and, when
enabled, its own IR transmission feedback. The terrain control excludes peer messages, position,
attitude, quaternion, compass, collision notification, accel_one, gyro_max,
voltage, battery, charger, wheel, LED or matrix telemetry. There are no
grade, friction, contact label, cell count or evaluation ports. The old
oscillating platform is still confined to the synthetic read test.

### Reproduce the comparison

Use fresh output roots. Set the same seed through the bounded audit.
Level is checked against the committed sensor audit. Each compact reader
rests after every room, replaying the second room in a new worker. The
raw history is empty immediately after sleep. Probe its summary separately.

~~~powershell
node --test pandora/test_dreamscape_health.mjs volumes/test_dreamscape_sleep.mjs pandora/test_dreamscape_terrain.mjs
foreach ($world in "level","terrain") {
    $out = "spawn/local/$world"
    $flags = @()
    if ($world -eq "terrain") { $flags = @("--terrain") }
    python -m pandora.dreamscape_audit "$out/standard-1" @flags
    python -m pandora.dreamscape_audit "$out/growing-1" --growing @flags
    python -m pandora.dreamscape_audit "$out/standard-1" --reads
    python -m pandora.dreamscape_audit "$out/growing-1" --growing --reads
    python -m pandora.dreamscape_audit $out --compact
    python -m pandora.dreamscape_dusk "$out/standard-1"
    python -m pandora.dreamscape_dusk "$out/standard-1" --corners
}
python -m pandora.dreamscape_compare spawn/local/level spawn/local/terrain
~~~

[Aggregate](dreamscape_terrain.json) and [findings](../log/2026-12-17/1655-dreamscape-terrain.md).
Only the aggregate leaves the local run folder.

## Telemetry and a second Lumen

Use a fresh folder and keep --telemetry on resume. This selects the regular
roster, terrain and two independently grown Lumens. The growing reader
comparison stays separate. Omit --rounds for the normal timed run.
The link check expects exactly two completed rounds.

~~~powershell
python -m pandora.dreamscape spawn/local/linked --telemetry --rounds 2
python -m pandora.dreamscape_link spawn/local/linked
~~~

Ten rolling guests receive simulated instruments. Pillbugs and krakens
keep their native worlds. Lumen broadcasts to the other nine. Only the
second Lumen (seed offset 17) sends back to the first. Each still lives in
its own box. The ideal relay maps the four active emitter bits directly to
receiver bits and delivers the encoded channel one tick later. No ranging,
occlusion or shared collisions. Silence has no message. Own feedback stays
separate. Position and scoring never enter the packet.

Shell spin integrates every 5 ms into xyzw orientation, pitch/roll/yaw in
degrees and clockwise heading from +Y north (ill-conditioned near vertical
forward axes). IMU vectors retain world axes. accel_one is magnitude in g.
Only the latest wall event per 100 ms reaches the next packet. Its nine
fields use step acceleration in g, axis flags, absolute impulse components
in mN s and approach speed in cm/s. A virtual unplugged 1 Wh pack reports
3 to 4.2 V linearly with remaining charge. Load is 0.2 W plus 2 W per
squared newton of drive. Low and critical start at 20% and 5%. This gauge
does not throttle the motor. These are simulated proxies with no hardware
calibration. Gyro saturation, wheel, LED and matrix feedback remain absent.

The [two-room experiment](../log/2026-12-17/1930-dreamscape-telemetry.md)
compares a muted copy on matched packets with the live run. Keep the
original --terrain --lumen as a separate control.

## Three Lumens in one room

~~~powershell
python -m pandora.dreamscape spawn/local/trio --together --rounds 2
python -m pandora.check_dreamscape spawn/local/trio 1
python -m pandora.check_dreamscape spawn/local/trio 2
~~~

Use a fresh folder, then repeat the first command there to continue.
This profile runs only three independently grown Lumens, sharing the
same surfaces, light, clock and walls. Each keeps its own charge, spin,
memory and previous send. Every 5 ms, Prism's equal-mass contact rule
resolves overlapping shells after terrain motion. Peer impact ticks count
100 ms intervals with a closing impulse, including repeated pressure.

Previous sends reach other centres within 16 cm at reception. Receiver
bits combine by OR. If two codes differ, the message port stays absent.
There is no directional attenuation or occlusion. Brains get neither
peer identities nor coordinates. The separate-box --telemetry control
remains available. See the [first run](../log/2026-12-17/1941-dreamscape-together.md).
