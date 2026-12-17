# Where should a nested join ask for its address?

Prediction before running at 2744f0e5. Intervenability and composability.
Lookup on information harmonics, rivers and question routing gave no
combined part. Reuse trace_flow's learned joins, Chomsky flow at
d1f49856 and the tributary age protocol (seam-return, local 1151
experiment on b1bcab35). L50 suggests pairing every comparison by
start. Hold the source and probes fixed while moving one observer.
The material has no payload. Its source will stand for one address bit
in a separate, offline receiver experiment.

In each mature placement compare the same A trunk's directed edges
4 and 20 (zero based, before and after the midpoint). One excitation
per known trial. Observe passage or absence only. Predict more lost
source information downstream, particularly after capture. Reverse
the first 32 B writes as a paired history control. A tie across sites
would weaken the case for moving the question. Test on fresh probes.

Nest ordered joins over 2, 4 and 8 independent signs. Expect the
population sum to survive all lost addresses and the last sign to
depend increasingly on interactions. Compare replacing one address
to replacing all. A pure marginal ranking should miss the address.
Check a direct read and a swapped address. This tests an instrument
for brain design, with supplied questions, independent channel copies
and stable answers. No behavioural vote.

## One recurring design test

At each boundary name the next question. Find two inputs the proposed
summary merges. Can the same continuation distinguish them? Change
the index while keeping the values fixed, then the selected value
with the index fixed. Where an answer changes, probe on each side of
the junction. Repeat with the whole circuit as the next unit.

* At a sensory junction, ask whether total activity is enough or which
  receptor fired matters. Test with equal totals and exchanged sources.
* At a memory boundary, ask whether the same observation calls for
  different recall after two histories. Keep the records fixed and
  exchange their retrieval cues.
* Between circuits, ask whether a shared signal still identifies the
  body side that needs it. Swap sides and then restore the index alone.
* Across the body loop, compare the next sensation after the same
  perturbation. An apparent loss may already be resolved by movement.

These are proposed interventions. Pandora can coordinate the question
and the hive can build the offline assay. A developmental change would
require a validated Mendel genome, live volume learning and disconnected
restart. No observer here chooses anything for a creature.

## What the grammar preserves

[Reader](../../library/methods/question_flow.py) and
[tests](../../pandora/test_question_flow.py). Each leaf contains one
error of +1 or -1. Each level uses a common append or prepend bit for
all pairs, from the interpreter shelf. All 8, 64 and 2048 assignments
preserve count, sum and sum of squares. A last-sign query instead
addresses a leaf. Flip one order bit and half the answers change,
even though either setting alone predicts the same fraction positive.
Flip just the selected sign and every answer changes.

Chomsky flow over uniform inputs gives these fractions of squared Walsh
coefficients of the signed answer, grouped by number of variables in
each term. Read costs count immutable bit replies, including order bits.

| Leaves | Order 1 | 2 | 3 | 4 | Marginal reads | Lookahead reads |
|---|---|---|---|---|---|---|
| 2 | .5 | .5 | 0 | 0 | 2.5 | 2 |
| 4 | .25 | .5 | .25 | 0 | 4.375 | 3 |
| 8 | .125 | .375 | .375 | .125 | 6.34375 | 4 |

Marginal ranking starts with a value. Lookahead asks for order first.
The harmonics here measure interactions over assignments. No temporal
oscillation or physical frequency was measured.

## Where the source survives

[Collector](../../library/methods/river_probes.py) and [frozen counts](../../library/methods/river_probes.json).
Rebuild the 24-edge modal prefix after 1024 A writes for seeds 121–126
and 131–136. For all 41 near placements, interleave 512 A and B pairs
with B either unchanged or its first 32 draw vectors reversed. At each
edge fit whether passage indicates A or B with 256 probes per source
(streams 40/41, ties favour A). Test with 256 more per source on frozen
material (140/141). Counts are [A, B] rows by [early, late] columns.
A known trial boundary makes absence observable. No arrival time or path
prefix is given to the decoder. Placements share seeds and probes.

Across 82 histories early source accuracy was 97.47%, late 86.88%.
Where B crossed edge 20 on a majority of fit trials (21 histories),
late accuracy was 50.58% vs 97.48% early. Elsewhere late reached
99.38% vs 97.46% early. This grouping uses one edge, a proxy distinct
from the tributary study's eight-edge capture. At seed 126 position 0,
A made 247 late crossings on test in each history. B changed from
0 to 255. The downstream reader loses the distinction in one history.

## Combining the measurements

For each placement give the lower address bit the balanced channel and
the upper bit the reversed one. This is a supplied pairing. Under
independent copies and fair independent signs, expected last-sign
accuracy is (1 + product of source accuracies)/2. Any wrong address
selects a different independent sign. A direct perfect address gives
100%, one permanently inverted bit gives 50%. With one channel repeated
at depths one through three, late scores are 93.44%, 90.01%, 88.17%.
The score is calculated from test frequencies, not measured in a
connected cascade. Correlated errors or values would change it.

| Observation sites | All 41 | 20 from seeds 131–136 |
|---|---|---|
| Both late | 88.42% | 90.13% |
| Only lower early | 91.27% | 92.16% |
| Only upper early | 93.11% | 94.70% |
| Choose one early on fit | 95.43% | 95.79% |
| Both early | 97.77% | 98.59% |
| Choose each independently on fit | 99.23% | 99.76% |

With one early read, maximize the predicted product on fit probes.
Against upper early this wins 6, ties 28 and loses 7. A few large
rescues drive the mean. Independent site choice was added after the
initial comparison. The seed subset was already used in the original
river work. New probe streams test decoder transfer only. Calibration,
wiring distance and having access to both sites are unpriced. Next,
withhold trial boundaries and test a physical cascade for correlated
losses. [Exploratory lead](../../debt/pool/2026-12-17-an-upstream-read-chosen-from-river-probes.md).

## Replay

The first command needs only the committed counts. For the full grammar
audit use a trusted Chomsky checkout at d1f49856. Regenerating counts
requires the sibling river working files (pandora.river, pandora.tributaries,
mendel.river and volumes.river from the 1151 experiment, still uncommitted
at measurement, NumPy 2.5.4). The collector writes only the local JSON.

    python -m library.methods.question_flow
    $env:CHOMSKY_SCHOOL = (Resolve-Path ../cc-cajal16).Path
    python -B -m library.methods.question_flow --school $env:CHOMSKY_SCHOOL
    python -m unittest pandora.test_question_flow pandora.test_trace_flow pandora.test_chomsky_trace
    python -B library/methods/river_probes.py PATH_TO_RIVER_CHECKOUT

All 13 targeted tests passed with the school enabled.
