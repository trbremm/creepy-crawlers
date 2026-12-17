# Dreamscape

An overnight rotation of twelve simulated individuals. No connection to
the robots, live console memories, model services or hive. From the repository
root with the lab Python environment and Node 22.17:

~~~powershell
python -m pandora.dreamscape spawn/local/night --hours 8
~~~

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
