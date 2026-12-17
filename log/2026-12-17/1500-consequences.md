# Can delayed consequences choose the question?

Owner goal. Keep growing! Can the volume learn from the consequences
when to finish answering the original question and when to switch to
the new one?

Prediction before running at 7caa0303. Intervenability. Oppenheimer
returned the [council](1419-valve-council.md). Its trace protects
launch at the expense of current answers. Lookup eligibility delayed
reward plastic offered no direct port. Reuse the pre/post link trace
idea from neurons/plastic.py, gating its write by a later consequence,
and the existing three-dimensional branch interpreter. Keep the
strong always-carry and always-current controls. This is the missing
priority port on an isolated field, not a supported body or a motor
experiment. No model in development, learning, decisions or restart.

Give each board a hidden balanced assignment of two inlets to each
contingency, and invert that assignment under a second background
colour. Neither colour nor inlet alone predicts the objective. Each
inlet must sometimes carry forward and sometimes switch. Present a
second independent pulse at the switch. Score a noisy common outcome
after both have passed. No source, correct sign, packet identity or
branch-specific error enters the plasticity rule. Compare with
the same outcomes shuffled in time and no feedback. Freeze learning
and cross question shapes, walks and gaps. Predict a gain on both
types of conflict, a drop on unannounced reversal and recovery after
more experience. A gain under shuffled feedback or no loss on reversal
would challenge causal credit. Keep all silent and duplicate replies.
Test the familiar 237–260 set first and reserve 189–236 for replication
of the protocol. All boards are reused.

## What is supplied

Pandora presents fixed paths. Mendel validates a priority card with
retention .75 and trace decay .99. The field develops on 512 walks
using inlet-specific chemical channels. It inherits the council's
contact direction and inhibition. At each active site two local
inputs compete to drive an answer, the travelling bias and the
current broadcast (wins ties). The original still travels if the
site switches. Each binary background has its own pair of weights.
A firing site with different biases accumulates each input current
times its own signed output, decaying every tick. Six silent ticks
after both walks, each tagged pair retains .75 of its weights and adds
the outcome times its trace. Then traces clear. Where both inputs
agree the update cannot change their ordering. An incorrect output
can favour the other input without the environment naming it.

The environment pays +1 for exactly the requested unordered pair
of signs and -1 otherwise, flipped independently with probability .15.
The first inlet owes its launch sign if world[inlet] XOR background
is true, the new sign otherwise. The second always owes the new sign.
Each learning block has 192 pairs on development streams, signed
AB to signed AD at gap 1. The frozen test uses probe streams
(same path shapes may recur), signed AC to signed AB at gaps 2 and 3.
Every path pair appears under both cues. Each board has 96 agreement
and 96 conflict trials. Require exactly one correctly attributed reply
from each wave. A shared event cannot pass. All misses count.
The sham receives the trained arm's outcomes permuted over the same
training stimuli. Reversal first rescores frozen replies, then pays
the inverse rule on another 192 trials before repeating the test.
Swapping just the cue is equivalent in aggregate to reversal here.

During setup a bad probe offset sent walks through the wrong ports
(seed 237 had zero exact pairs). Corrected against the council probe
layout. Paired the two test backgrounds exactly after that diagnostic
and restored the external cue following frozen exams for checkpoint
equality. Both reported cohorts use this same corrected protocol.

## Results on conflicting answers

| Both answers exactly right | First 24 / 2304 | Repeat 48 / 4608 | Total / 6912 |
|---|---:|---:|---:|
| Current broadcast | 1102 | 2147 | 3249 |
| Carry original | 1089 | 2132 | 3221 |
| Shuffled outcomes | 1153 | 2175 | 3328 |
| Learned | 1978 | 3700 | 5678 |
| Reversed, frozen | 226 | 594 | 820 |
| After relearning | 1954 | 3688 | 5642 |

Use right minus same for conflicts and opposite minus same for
the reversal. Omitted counter keys are zero. Finishing was harder
(2598/3456) than switching (3080/3456). Learned beats all three
controls on 67/72 boards. Exceptions are 193, 194, 202, 213 and 214.
Trials within boards reuse paths and weights.

On seed 237 the isolated restart test forks the same pending trace.
The first reply is positive. Reward keeps it positive. A penalty
changes it to negative on replay while leaving the second negative.
The other background retains the original response. Fresh processes
allow only the two source files, with no hive, network or scorer.

Seed 214 scores only 9/96 conflicts vs 25 for carry. Across all
192 tests the learned arm has one reply each just 36 times vs 98
for carry. At tick 20 of a probe from inlet 3, site (5,7,1) is free
to fire. The old AC bias yields -1 and the new AB bias yields zero.
No spike, no tag, no local change even with a penalty. This example
exposes a blind spot without explaining all misses. Next test a trace
of attempted input at silent sites against a matched sham, counting
extra replies as failures.

This supports consequence-dependent local selection given two
supplied alternatives, distinguishable contexts and explicit feedback
boundaries. It leaves continuous overlapping credit, discovering the
cue itself, fresh geometries, density and embodied learning open.
[Verification lead](../../debt/pool/2026-12-17-local-eligibility-can-learn-which-question-to.md).

    python -m pandora.priority_school --save pandora/results/valves/priority-first.json
    python -m pandora.priority_school --start 189 --stop 237 --save pandora/results/valves/priority-repeat.json
    python -B -m unittest pandora.test_priority_school pandora.test_valve_council pandora.test_branch_field pandora.test_branch_relay pandora.test_branch_valves

All 19 tests passed across the priority and prior suites.
