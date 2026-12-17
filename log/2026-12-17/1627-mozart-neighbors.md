# Can neighbouring receptors learn different questions?

Prediction at 0496084a before scoring. Lookup lateral suppression
receptor moire found no direct lesson or shelf job. Reuse the
[angle fixture](1616-mozart-angles.md), exact held-out split and
regional slow-feature control. Intervenability. Interpret moiré as
overlaid persistence patterns. Supply a slow and faster alternation
of two three-way relations, runs of 16 and 4 exposures, balanced
jointly. Both neighbours get exactly the same examples. No relation
index, answer, phase, run length or clock in their updates.

Expect a learned lateral subtraction to reduce shared activity.
Require two different held-out questions, weaker agreement above
65%, beating both cut and shuffled-neighbour controls on at least
four of six fresh boards 261–266. Measure output correlation,
projection angles and both assignments, accepting sign flips for
scoring only. Check shuffled experience, exchange which question
persists longer and compare regional whitening. No downstream
decision or body. This is a fixed-input repeated-replay school.
Use one directed neighbour synapse so the two positions differ
in anatomy but have no assigned content. Compare removing that
synapse after learning to see whether the contacts themselves
specialize. Count all boards.

After 261 and 262 and the regional control, before checking starts.
Board 261 failed even with the regional solver and 265 had constant
sign there. Lookup receptor collapse start found no additional shelf
job. Evaluate those same regional weights on training examples and
odd sums with familiar starts before attributing loss to a changed
start. Expect higher agreement with familiar starts on those two.

## Procedure

[Commands](../../mozart/README.md) and [raw evidence](../../mozart/neighbors).
Pandora constructs three shelf rings and a 192-site Mendel Chorus
volume per seed, using the previous activity fixture unchanged.
Use all 2048 even-sum delay triples once per stream and test on
2048 odd-sum triples with new start snapshots. Each pair of rings
remains exactly balanced. For efficiency the original run cached
the two unlabelled site matrices per seed before fitting. The CLI
regenerates them. Two independent initial weight vectors, identical
across conditions within a seed. Same centered, standardized site
traces for both. Supplied trial boundaries and exposure order.

One directed connection learns signed cancellation. At each round
estimate the coefficient predicting the second response from the
first as their mean product divided by first-response mean square.
Subtract that component from the second. This can learn either sign.
Divide each resulting response by its own standard deviation.
Replay the two adjacent responses as a mean trace, zero beyond
the ends. Each input contact accumulates its own input times the
difference of that trace and its current cell output, averaged over
the replay. Apply decay 1e−5, step .015 and momentum .993 for 1536
passes with the trace held fixed. Repeat 16 rounds. Freeze after
refitting the lateral coefficient. The slower pattern and faster
pattern exchange in a second school. Random order destroys both.

These updates are local in which signals each contact needs, with
substantial external replay and timing scaffolding. The implementation
uses cached matrix products to accelerate exactly the same batch
delta rule. A test compares that operation with explicit residuals.
This is neither online growth nor an acting body. The regional control
uses the two leading slow directions after whitening. No evaluator
or hive in the update. No phase products in the receiver.

Cut keeps the coefficient zero throughout. Shuffle fits against a
permutation of the first response and uses a separate test permutation.
Opened removes just the final subtraction. Compare acute angles in
standardized coordinates (feedforward only for shuffle), absolute
held-out response correlation and positive counts. For each of the
two one-to-one assignments of outputs to questions, score held-out
sign agreement allowing independent polarity flips and half credit
for zeros. Take the larger minimum. This optimistic evaluator can
exceed 50% by chance. No assignment or polarity is given to the cells.

## Findings

The predicted reduction in shared activity held in the mean.
Useful specialization missed the four-board criterion. The table
averages six boards and counts those above 65% on both questions
under the better one-to-one pairing. All passing live boards beat both controls.

| School | Weaker agreement % | Absolute correlation | Degrees | Pass |
|---|---:|---:|---:|---:|
| Directed subtraction |63.35|.121|85.95|3|
| Opened after school |62.61|.152|83.16|2|
| Cut throughout |52.03|.807|32.23|0|
| Shuffled neighbor |52.02|.799|32.53|0|
| Regional solver |62.78|.092|85.63|3|
| Fixed random |50.59|.466|87.41|0|
| Directed, persistence exchanged |59.06|.125|83.90|2|
| Directed, scrambled order |51.46|.085|87.22|0|

Board 262 illustrates a developmental effect. With no neighbor both
outputs scored 91.94% on the slow relation. With subtraction the
first scored 91.94% there and the second 80.62% on the other.
Their off-question scores were 51.32% and 51.12%. Disconnecting
after development left 80.71% on the second. Swapping the repetition
rates moved the first to the other relation at 91.46%, while the
second fell to 55.18% on the newly faster one. Boards 263 and 266
cleared the bar in both orders. Board 266 dipped to 64.7% when
opened in the original order. Board 264 reached only 58.2% live.

The regional diagnostic also failed on 261 and 265 even on training
examples (52.05% and 50.39% weaker agreement), then 52.25% and
50.44% with unfamiliar delays and familiar starts. Fresh starts
hurt some scores but cannot explain those failures. Board 265's
second live sign was constant across all held-out chords.

All six unit tests passed. A fresh CLI run for 262 exactly matched
the cached run across all arms. The start diagnostic reproduced all
six regional control records. The same agent ran these checks.
Independent verification pending. No claim of spontaneous selection
of persistence, natural moiré physics, general online learning or
behavior. Next hold order fixed and vary only the faster run length
to separate inadequate persistence from a missing joint signal.
