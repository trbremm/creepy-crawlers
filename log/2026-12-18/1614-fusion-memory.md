# Fusion 2 — what survives two joins?

Lab #324, starting from a676e0e8. Follow [the boundary pilot](1508-fusion.md).
The milestone is four inherited predictive sheets, a learned association
requiring every join, and reliable access when two contacts overlap.
Remain at four volumes if earlier responses, timing or overlap fail.

## Predictions and reuse

A blind memory adviser and a Council developmental reader independently
warned that common dynamics could mimic inheritance. Both predicted that
exchanging learned contacts alone should reverse pre-feedback predictions.
The reader requested jitter and the adviser asked for balanced tests.
The controls test all three seams. L193 motivated holding clocks fixed,
L29 varying delay and L233 comparing regular and irregular spacing.
Reused the Genesis address swap (aaab0144), temporal contacts (119b3968),
and Voice timing school (1938bf04). Recorded assisted address reuse with
Pandora. Codex designed the task, adapted code and performed the analysis.
No hive or model votes in the spring worker. External schedules, teacher,
conditioning and examiner are supplied. No autonomous curriculum.

## What actually grew

The Mendel card grows four 175-site Voice leaves and three whole-face
joins. Fuse A with B and C with D, then AB with CD. Preserve every site's
motion, every edge load, the eight-frame traces, delayed contacts and
local identities. Add 25 unloaded springs per join. The 700-site count
excludes prediction sheets, traces and seven banks of tactile contacts.
Each leaf has a separate 25-site delayed prediction sheet. Its inputs
come from the shared physical lattice. Local residuals recruit, adjust
and retire conducting contacts, retaining dormant credit. The temporal
prediction precedes incorporating the current displacement.

The other task uses signed tactile outcomes on dedicated ports. Each
leaf or join acquires a bank of eight possible local contacts from its
distal face. Opposing tap differences are rectified and normalized.
An outcome pulse on the next tick changes weights by local prediction
error. The examiner chooses the port, interval and outcome. This tests
new learning from transmitted sensation. The new port does not require
combining parental forecasts. The timing sheets also do not drive these
signs. Earlier tactile ports receive no further teaching after joining.

Each school has three shuffled blocks. Each direction occurs three
times per block except the last, which occurs once. This is a rare
association, not a test of a semantic exception. The two worlds share
identical inputs and opposite outcomes. Individual directions, ordered
by their receptor index, follow +−, −++−, ++−+−−+− up to inversion.
Observe from independent clones at 32, 38 and 59 ticks. Abstain below
or at .01 forecast magnitude. Score every cue equally. Each teaching
trial starts after 72 quiet ticks. Delay sweeps here occur after school,
unlike the immediate post-join pilot.

## Results and decisions

Histories 11, 29 and 47 were developmental. The same outcomes held on
101, 103 and 107, fresh practice orders over familiar meanings. These
are repeated histories rather than independent new worlds. An early
alternating sign fixture let a half-turn preserve some labels. We changed
to opposite signs at opposite points before the six-history comparison.

* Each protected assembly retained 16/16 parent signs, learned 8/8 at
  the new port from a silent start and kept all seven infrequent signs.
  Donor-only swaps reversed 24/24 while wave and temporal states matched.
  Blank contacts, a half-turn address mismatch and every separate cut
  eliminated the corresponding correct answers. Unprotected assemblies
  also scored 24/24. This score alone hid loss elsewhere.
* On held histories normalized displacement error averaged .249 with
  supplied write protection during higher-level practice and .732 with
  continued plasticity. Disconnecting prediction gives 1. Each open
  assembly had an empty fourth sheet. Protection retained every cell's
  learned state, while traces and motion continued to change. Leaf-only
  error averaged .225 before fusion on different physical trajectories.
* Matched 1056-tick follow-up on the protected states, then 72 frozen
  ticks. Quiet with free writes left about 10 active links and .956 error.
  Locking connectivity kept about 1429 links yet error was .946.
  Free uniform re-exposure gave .707, rare-only .753, frozen weights
  .249 across exposures. Locking for two trials then releasing gave
  no clear benefit. This is supplied sensory replay, not self-generated
  dreaming. Use the crossed challenge for this comparison. The first
  regulation panel confounds protection with replay and cannot isolate it.
* Moving the read one tick later cost one sign per history. The primary
  paired test passed at 12-tick gaps but failed at one and six. Its zero
  gap repeated-site trial cannot test multiplicity. The extended control
  excludes same-site simultaneous input and tests all remaining pairs.

Across the three held states, at the supplied arrival times, the paired
readout recovered 72/84 simultaneous pairs. Single-ended taps recovered
84/84, including all 12 antipodal cases. At one tick both passed 24/192,
at six ticks 24/192 vs 168/192, at 12 ticks both 192/192. The examiner
uses the same .001 margin. It observes copies of the live sensor without
the one-way sheets. A single-ended response sign is calibrated externally.

### Can the receiver find its own clock?

An additional diagnostic fits shared causal ridge filters on eight
isolated singleton clips from rest, with a supplied tick-59 target.
Evaluate all 852 paired clips across five gaps and three restored states.
With 16 frames the correct directions rank first on 852/852 given the
times and event counts. The .5 threshold missed every event. A subsequent
half-height singleton calibration plus a one-tick peak detector recovered
120/192 complete streams at gap 24 and zero at every shorter gap. At gap
one it emitted 256 extras and missed 24 per history. Two adjacent peaks
on the same line cannot pass this detector. The reader is diagnostic
software outside the animal. This establishes recoverability under timing
assistance only. Both advisers concurred that memory protection remains
supplied. Do not double yet. Next separate an echo from a second arrival
using identical first contacts and an omitted-second control. Charge
extra pulses as well as misses. Recheck all old clocks.

## Replay

From the repository root with Python 3.13, NumPy and Node 22.17 or newer,
use fresh output directories for the last two experiments.

~~~powershell
python -B -m unittest pandora.test_fusion pandora.test_fusion_memory pandora.test_voice
python -B -m pandora verify fusion/settle
python -B -m pandora verify fusion/memory
python -B -m pandora.fusion_report
$run = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
python -B -m pandora.fusion_challenge "$run/results" "$run/checkpoints"
python -B -m pandora.fusion_stream "$run/checkpoints" "$run/calibrated.json"
~~~

Compare parsed results with fusion/challenge. The growth run itself
restores each final assembly and repeats its assay in a fresh restricted
process. The challenge independently rebuilds held states and checks
their hashes. The unit test also restarts during learning and compares
cut tissue with two independent leaves. No physical deployment, density
sweep, trained navigation or eight-volume qualification.
