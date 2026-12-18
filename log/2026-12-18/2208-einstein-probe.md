# Which distant joint did my movement change?

Before runs, lab #360 codex:einstein-probe, starting 89ad05408.
The external intervention map in 2143-kraken-arrivals needed a matched
counterfactual. Try to learn an action response without ever seeing the
other branch. Reuse Kraken's local exploration and delayed traces. L06
and the 2021 fly efference controls warn to check the sign and address of
the copy. The growth brief's site binding cannot learn motor effects.

Prediction. With independent signed motor fluctuations from living tissue,
a delayed contact correlating its own fluctuation with later local speed
change can recover a response across joints. Expect the active mantle
to make this harder than a single anchored arm. Compare plain correlation
to a shared local error with predicted contributions subtracted.
Use a learner without limb geometry or branch labels on either body.
Score other joints only. After freezing compare a previously unseen single
pulse against its omitted twin. Primary target at 20 ms. Inspect 40 and
80 ms, without a second observation. Require lower squared error than
zero, wrong address, and anonymous response averaged across off-diagonal
contacts across fresh seeds on BOTH bodies. A benefit on one body or in
the pooled mean alone is insufficient. Verify cut, sign and restart.
If this fails, inspect the timing and nuisance drive before changing
the readout. A measured gain is not evidence the animal uses it.

## First iteration

Old streams and development seeds 11, 29, 47, depth 8, gain .16, 1200
ticks. All six beat zero, anonymous and wrong address on 20 ms RMSE, but
all Kraken 40/80 ms fits lost to zero. Ink 11 error .04148 vs .00237
and .00268 in the other two. Inspection identified an exact temporal
alias. The seed used the same Weyl increment as the generator stream.
Subtracting the increment times (address+1) left identical residuals on
0/4, 1/5 and 2/6 for 11. Those channels are shifted four ticks in time.
Predict unmixing should recover Ink 11 and improve Kraken 11 at 20 ms.
Additional hypothesis: a direct velocity fit to a delay line of combined
local baseline and exploratory commands can reduce accumulation error in
the tail. Motor copies include the probe alone or the total root command,
never the simulator's reaction. Hold the physical movement identical in
the comparison. Do not select contacts from the exam.

## Second iteration and action test precommitment

Version 2 uses a different seed stride, same stream advance. First launch
stopped before scoring on a missing total-trace allocation, then fixed.
Ink 11 dropped from .04148 to .00279 rad/s, swim 11 from .03767 to .01809.
At 20 ms, summed increments on other joints beat zero, wrong address and
anonymous response in all six. Direct and total commands did not fix all
40/80 ms losses in swimming. Keep the primary summed-increment rule unchanged.

New test before scoring. Can learned effects drive an unpractised action?
Freeze after unguided motor babbling. Give opposite signed needs at two joints
with their own probe motors unavailable. An inherited reciprocal readout
sends each need back through the same contact. Active remaining terminals
share .20 command norm. No action targets in training. In the swimmer, the
ordinary mantle continues to move, and only the extra motor path is blocked
at these joints. Require improvement versus omission, rotating commands on
available channels and reversing sign. Score change of velocity contrast
relative to matched omission after 20 ms AND report raw direction with
ongoing motion. Test all 28 pairs both ways. Pair members are dependent.
Use fresh seeds 103, 211, 397 with differing food layouts and a hidden
signed permutation in the probe wiring, the same learner on both bodies.
Require at least 80% causal direction hits and higher mean signed change
than rotated commands for each body and seed. Preserve the 20 ms prediction
gate with controls corrected for the wiring. Compare against the earlier
200-tick checkpoint and examine failure cases. Keep terminal allocation
distinct from learned anatomy. No sustained steering claim.

## First frozen transfer and stronger control

On hidden wires at ages 1133, 1169, 1200, the learned action moved the
signed contrast in the requested direction relative to omission in 504/504
Ink and 498/504 swimmer trials. Actual contrast had the requested sign in
447/504 and 285/504 respectively. In swimming the original mantle was
still active at every joint. Now remove all direct torque commands at
both target hinges at test, including the original mantle there. Keep
the other ports. Use three further seeds 503, 617, 811 and wiring fixtures.
Predict same 80 percent relative criterion. During identical movements
train parallel contacts receiving their own copy one tick late or never.
Predict that the late copy will lose relative accuracy and mean signed
effect. Require cut contacts to produce no extra movement. No guarantees
on absolute contrast while the body is already moving.

## One tick can reverse the action

New wires and seeds, both target torques zero throughout every action test.
On-time contacts gave 504/504 helpful changes on Ink and 498/504 in water.
A one-tick copy delay during development gave 0 and 30. A cut matched
omission. Absolute correct contrasts with on-time copies were 479 and 279.
One rotated control reached 168/168 Ink 811, but the improvement magnitude
was lower. Report that exception. A sign alone is not a map.

Final test, separate seeds 947, 1151, 1429. Assign a mix of 0, 1 and 2
ticks of copy transit across the axons, with unknown signs and permutation.
The learner gets only arriving pulses. Keep two ticks of local velocity
memory and fit each received pulse against several relative times. Use
the strongest direct velocity response across all sensors to select a
tap per axon. This is a supplied competition, not a learned clock rule.
Predict recovery of at least 90 percent of the offsets collectively and
80 percent helpful blocked actions per body and seed at the last checkpoint,
beating each single shared tap in mean change. Include already moving
bodies, no teaching labels. An actual plant delay could be confounded
with transit, so this is a test within one timing convention.

## Result and boundaries

[Figure](../../docs/kraken/probe.svg) and [per-run records](../../kraken/results/probe-timing/tests.json).
At the 1200th training tick, all 48 relative taps matched the assigned
copy timings in six fresh runs. The 48 are eight channels in each run,
with the three cable arrangements repeated on the two bodies. No independent
claim about 48 separately randomized worlds. Each test restores the same
body before each of 28 pairs in both directions. The readout changes a
velocity difference, not necessarily both velocities in opposite directions.

| Final mixed-delay test | Helpful / 168 | Ended in requested direction / 168 | Mean signed gain in rad/s |
|---|---:|---:|---:|
| Anchored, separate taps |168|162|.6131|
| Anchored, one tap at 0 / 20 / 40 ms |166 / 56 / 116|140 / 74 / 103|.3220 / -.0995 / .1698|
| Swimmer, separate taps |166|96|.1742|
| Swimmer, one tap at 0 / 20 / 40 ms |148 / 99 / 94|88 / 85 / 86|.0816 / .0151 / .0120|

With no extra command, 84/168 end in the desired direction on each
body because both signs are tested. Each body's three runs pass the
predeclared mean and relative gates individually. Ink 1151 and 1429
also reached 56/56 helpful at the shared zero tap. Its effects were
smaller. Two misses remain in swimmer 1429. Improving the sign relative
to a matched branch is much easier than overcoming existing movement.
A single 20 ms improvement does not show walking, sustained pursuit,
a spontaneous goal, benefit from probing during a task or task reward.

## How to reproduce

From the repository root with Node 22.17, Python 3.13 and NumPy:

    python kraken/check_probe.py
    python kraken/check_probe.py timing block exam v1 v2

The first command checks the stored gates. The second runs all 30
development and challenge trials in temporary folders and compares
the parsed evidence, including training traces, command examples,
counterfactual outcomes, weights or timing taps and restart digests.
To make one new result set use the corresponding pair of commands:

    python -m pandora.self_probe OUT 1
    python kraken/probe_report.py OUT

Replace 1 with 2, exam or block for the other stages. For the timing
challenge use python -m pandora.probe_timing OUT alone. The folder
kraken/results/probe-v1 corresponds to 1, probe-v2 to 2 and the other
folder suffixes match the argument. Numeric scores are in scores.json
where applicable. Tests are in tests.json. Read compressed synthetic
logs with gzip and json. To regenerate the SVG from stored evidence
run python kraken/probe_figure.py. The PNG is a 1200 by 630 Edge rendering.

## What was supplied and what grew

Pandora launches the rounds offline. Mendel validates a bounded organ
with eight sources, eight receptor cells, eight history positions
and zero response weights. There are 512 directed lag contacts per
bank. Each bank of weights lives in the volume. The incoming bus is dense.
An additional memory of two samples and competition across three offsets
are provided in the last assay only. No measured map, desired wiring,
choice table, counterfactual, body Jacobian or solver state enters training.
This is new experimental tissue and a lab adapter, outside the shipped brain.

At 50 Hz each motor cell emits a pseudorandom signed .16 fluctuation.
Training lasts 24 s with no goal demonstrations or teacher. Motor volume
output is added to the existing mantle's eight root commands in water.
On the original separate anchored MuJoCo tentacle it drives the eight
successive hinges directly under gravity. Both use the same segment
family and ten 2 ms integration steps. They train from zero separately.
The original Kraken keeps exploring and learning. Food orientations vary
with seed. The actuator fixture permutes and reverses the extra command
channels in all exam sets. Code and measurements are in kraken/probe.mjs.
Receptor input is simply eight hinge speeds in native order. Motor
orientation and cable identity do not enter the learner. At test a
local availability mask tells a terminal whether it can be driven.

The time trace x contains current and older signed copies in motor units
normalized by .16. For each receiver the new normalized speed increment
minus the sum of incoming predictions gives a local error. Each contact
adds its trace times that error divided by 64 plus half the age in ticks.
The accumulated response through a requested horizon predicts the
incremental effect of a pulse. A raw correlation bank and separate direct
speed and total-command predictors are comparisons only. Incoming copies
do not reveal an outcome. During the test, a signed need at a receiver
travels back through its learned first-response contacts to available
motors. Sum contributions and normalize the output vector to norm .20
unless all contributions vanish. This reciprocal readout, budget, motor
babbling and trial goals are supplied. The contact signs, strengths,
relative timing and resulting joint recruitment depend on development.
Same command norm does not mean same energy cost. No clipping in these
runs. No learning or readout needs the Python process after initial input.

During the mixed-delay trial the contact rule pairs velocity retained
for two ticks with the history of arriving copies. Each axon competes
over three positions using the summed squared strength of its learned
direct velocity contacts across the eight receivers. Its winning position
indexes the learned increment weights used for action. A delay of d
ticks should select 2-d if the first observed speed response dominates.
Device queues are separate from neural memory. The readout never sees d.
The observation is about relative timing only. Later mechanical peaks
or changing transit could move the winner. This does not identify a
fundamental propagation bound or prove the brain discovered time itself.

## Controls, reliability and remaining errors

1. Test the original probe v1, then v2. Both generate deterministic
   fluctuations. The old seed stride caused three identical streams at
   an offset of four samples for seed 11. Its observed 64-column lag
   matrix had rank 52. With the new stride all six v2 records had rank
   64. Changing the seed also changes motion. The old bad result is kept.
2. At 200, 1133, 1169 and 1200 ticks fork a matched omission and all
   eight isolated motor pulses at both signs of .13. A pulse lasts one
   motor tick. No future probe for four ticks. Assess only seven joints
   other than the driven one. Warm state, body, original neural history
   and all copied motor noise start matched. Swimmer feedback may diverge
   after the first command. Forecast controls include reversing the learned
   sign, permuting receivers about the source, and averaging remote gain
   after correcting for the physical wiring. The latter is a privileged
   evaluator. Report later three checkpoints together, retaining early data.
3. In exam only the two organ paths are blocked. In block and timing both
   requested hinge torques are zeroed for all action/control runs, including
   the existing mantle there. The hinges remain free to move. All other
   body forces, adhesion, passive dynamics and existing velocity remain.
   The assay asks for an increase in a chosen signed difference in hinge
   speeds. A helpful action strictly improves it compared with withholding
   the additional command in a matched body. Direction success uses the
   actual final signed difference above zero. Equal numbers of opposite
   goals and reused snapshots make comparisons paired and dependent.
4. Block trains matched copies on identical motion with the copy arriving
   normally, late by one tick, or severed. No alteration to the outgoing
   exploration. Rotation shifts six available drives one place. Sign flips
   all six. Severing leaves weights at zero and action identical to omission.
   Stored array order is learned, rotated, sign reversed, late, severed.
   For timing it is per-axon, all zero, all one, all two.
5. The original shared body confounds absolute motor success. Late blocked
   scores for Ink and swimmer respectively are 504 and 498 helpful out of
   504, versus 278 and 218 rotated, 0 and 6 reversed, 0 and 30 late and 0
   and 0 severed. With opposite needs and a reciprocal linear readout the
   reversal control is mathematically coupled. Rotation and timing contain
   more information. Early on-time counts were already 168 and 164 out of
   168, so these data do not establish that all 1200 steps are needed.
6. RMSE in rad/s, blocked seeds, off-source pulse test. At 20 ms the learned
   maps scored .00253 vs .13761 zero and .11813 anonymous on Ink, and .01814
   vs .10176 and .04135 in water. At 40 and 80 ms Ink scored .00270 and
   .00400 versus .05054 and .02673 zero. Water lost at both longer horizons,
   .01631 and .01683 versus .00946 and .01418. One-step actuator intervention
   differs from the earlier imposed velocity jump. No claim to solve that
   passive forecasting task or replace its external calibration in general.
7. Save at tick 100, continue 15 ticks, restore, require identical digest
   on continuation. Snapshots include the additional delay queues, cells,
   weights, generator state and body. Replay rejects network use and unknown
   genome fields. The lab records synthetic results only. The copy generator,
   local learning, readout and test budget are explicit. No replacement
   for a learned price decision, no independent shelf verification.

## Next discriminating test

Independently delay the physical response and its copy. A switch of their
relative times should move the selected tap. Increasing both delays equally
should leave it unchanged. If a deliberately slow motor breaks the method,
measure the first failure before adding further memory.

Final replay. All 39 numeric records from the five stages matched parsed
JSON exactly in separate fresh runs. The pool, lookup, 43 Pandora tests
and site build passed. Edge ran the existing swimmer, switched off credit
(.103 to .000 mean contact change on restart) and followed the journal link
to the new timing figure. The interactive swimmer is the original controller.
