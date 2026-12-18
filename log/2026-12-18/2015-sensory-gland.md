# When does a sensory channel earn more gain? Lab 343

Before training. Hold the lab 341 phase stimulus stream fixed across arms.
Only one entrance now rewards attending to the variation. Exchange roles
after 12,000 episodes with no switch flag to the pupil. Predict that a
slow local outcome signal will favor the useful entrance and reverse
after exchange. Expect fewer early splits than leaving both open. The
always-open arm may equal or beat accuracy. Failure to close the old
channel counts as failure even if the motor result is right.

L70 calls for rival causes. Reuse 341 and the prior-fluid idea from
Aster (2026-12-16 1808) and Kraken (2026-12-17 1216), whose constant
control warns against attributing gains to timing. The original spatial
geometry does not fit the two separated receptors. Growth brief's sparse
checkout recovery is unrelated. Compare direct local estimates, constant
gain, closed, forced open and crossed readout. No organism claim.
## Implementation

Run python -m pandora.sensory_gland with Python and Node 22. Optional
positional seeds 11 29 47. See lab 341 and [observations](2015-sensory-gland.json).
The prior Kraken reward test (2026-12-17 1415) illustrates a supplied
reward definition. Here only the existing binary report outcome returns.
No strategy correctness, hidden payoff assignment or stage enters the
volume. A gain of zero presents the opening as a constant .5. The local
detector still samples raw phase, so closing the downstream gate does
not save sensor acquisition cost.

The new Mendel card adds a local outcome learner to the lab 341 volume.
A receptor keeps payment estimates by sampled action and low/high
interference power. On a completed report, the selected estimate moves
.025 toward payment. After 24 samples in each bin for a motor, average
the absolute difference between its two estimates over eligible motors.
A local concentration closes .04 of the gap toward that signal per visit.
Open above .24 and close below .12. These thresholds, grouping, learning
law and release are supplied. The cell modulates the displacement reaching
the tree. It does not choose a probe. No spatial diffusion is claimed.
Instant uses the same outcome estimates and thresholds without the extra
fluid delay. Full, closed and half clamp gain throughout. Crossed uses
the other entrance's concentration. Mute, swap and raise change only
the readout of an already trained local pupil during frozen exams.

At entrance A (port 0) or B (port 2) equal phase variation is sampled.
Only one requires switching leads based on the cue. At the other always
following the current lead pays. Each 12,000-episode stage uses identical
opening sequences across arms. Stage two exchanges roles with new samples
and keeps the prior contacts, gates and motor history in a fresh process.
Seed 29 starts B useful, 11 and 47 start A useful. Each exam balances
eight common phases, two cues, two entrances and both binary truth and
foil values (128 cases). Flips count opposite choices between cue twins
out of 32 pairs per entrance. Exposure measures gain averaged over local
visits. Transition timestamps use cumulative visits to that entrance.
An initial audit rejected saved training states as though they were
frozen exams. Restricting the no-mutation assertion to exams allows
continued learning. Repeat each local exam in another offline process.
## Findings

All three opened only the useful channel, after 193, 181 and 347 local
visits. After the unannounced role exchange the old channel closed after
209,224,194 visits there. The newly useful channel opened after 217,445,437
visits there. Each changed once during that stage. Each frozen local exam
flipped the choice on all 32 paired cues at the useful entrance and none
at the other. The outcome reversal was experienced through later rewards.
It took hundreds of visits. Endpoint scores exclude that transition cost.

| Arm | Useful moves / 768 | Correct reports / 768 | Forks per seed before and after |
|---|---:|---:|---|
| Local concentration |768|768|12 then 15|
| No extra fluid delay |768|768|12 then 15|
| Always open |768|768|15 then 15|
| Always closed |576|672|8 then 8|
| Constant half gain |576|672|9 then 9|
| Crossed in school |576|672|11 or 12 then 15|
| Mute or swap only at exam |576|624|unchanged|
| Both open only at exam |768|768|unchanged|

Local control deferred three forks in each first stage. Closing a gate
never prunes tissue. Both entrances eventually had value, so the final
tree was as large as the always-open control. Half amplitude is a blunt
constant control: halving a binary contrast quarters variance and can
put it below the existing .07 split threshold. The open comparison and
the instant estimate matter more. This is learned conditional sensitivity
under a designed rule. It establishes neither a unique role for slow
fluid nor a metabolic saving. The detector still listens, its statistics
cost storage, and the exam is a small familiar task. Next compare rapid
spurious payoff reversals and persistent changes at matched exposure.
Score mistakes while adapting as well as the final result.

## Functional abstraction

Treat a gland as a regulator, independent of shape. The instant arm is
a two-threshold switch on learned differences in payment. It agreed on
all six endpoint gate configurations and counts but changed 20 to 109
local visits earlier across the nine transitions. It is not equivalent
when timing matters.

For a stronger test use python -m pandora.sensitivity_traces. Replace
the field by two local traces on opposite signs of the learned contrast.
For each eligible motor let d be its mean payment in the low bin minus
that in the high bin. Drive one trace with mean(max(d,0)) and the other
with mean(max(-d,0)). Each retains .96 of its old value and adds .04
times its input. Their sum evolves exactly like the field driven by
mean(abs(d)) in real arithmetic from matched initial states. Rectify
before averaging to avoid cancelling opposite motors. Keep the same
two thresholds and gain memory. Summation preserves the update and the
downstream readout. The extra directional information in the two traces
is discarded by this map. The experiment asks whether this survives
rounding, trajectory feedback and restart. It is a designed alternative
implementation of the same rule, not evidence that glands are necessary.

For seeds 11, 29 and 47 in both stages the paired traces matched the
single regulator on every recorded transition, tree, motor weight and
exam row. Largest stage-end concentration difference was 1.12e-16 or
less. The full seed 11 study and the earlier lab 341 pair digest also
replayed. Independent verification remains open.
