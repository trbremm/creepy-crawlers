# Does one question change which details matter at many junctions?

Prediction at 0713c527. Intervenability. Lookup on moire, hyperplane
and question projection gave no combined part. Reuse the 16/17
conjugate beat and double harmonic in transformer_shelf/fringe.py
(0147 reversed hive question), L63's indistinguishable histories
and clockless.py's four-source replay. L201 warns that a single
unchanged response need not imply equivalent designs.

Keep the tissue, edges and flag writers fixed. Broadcast one contrast
to every active reader. Ask AB vs CD, AD vs BC or AC vs BD. For each
reader compare its calibration histories with the bit clear and set.
Predict that changing the question can reverse whether the two histories
need separating. The second harmonic should restore the alternating
question. A common phase shift should leave every choice unchanged,
a relative slip should not. Compare plain source counts, always
retaining the bit and pooling it everywhere. If all readers can pool,
the top-level question has no demonstrated effect on local detail.
If a pooled decision hurts held-out answers, report the loss.

All 24 boards were used previously. No new learning or behaviour
claim. This is a hypothesis about design in a space of local evidence.

Inspection of the old calibration masks reveals two jobs for a flag.
At seed 144 two sources reach the same edge. At 142 one arrival must
be suppressed because another reader replies too. Compare preserving
silence as a third outcome with simply pooling equal answer signs.
Test the frozen procedure on 24 further boards (165–188). Expect
fewer bit consultations but no gain in answer accuracy over the
always-detailed circuit. The cost is reader consultations, not storage
or transport of the flag.

## Follow-up after a failed transfer

The local rule saved 513 reads on the earlier boards and zero on
165–188. Ignoring silence added duplicate replies. New prediction:
when a shared edge answers for both sources, a second reader can
stand down. Compare whole-circuit selection against rerouting only
the flagged junction and against one fixed wiring chosen across all
questions. At each site allow the existing rule, pooling, or silence.
Maximize correct calibration replies then minimize flag consultations.
Use no test outcomes for selecting a plan. Recheck on 189–212.

## One question, two branches

[Replay](../../library/methods/question_plane.py) and
[tests](../../pandora/test_question_plane.py). On transfer seed 195,
ask whether the pulse came from A or B, as opposed to C or D.
Calibration picks two edits. Edge 0 can answer for either state of its
flag if edge 8 stops answering. These are indices in the saved edge
list for this board. Each row scores the same 512 held-out pulses.

| Edits | Correct | Wrong | Missing | Multiple | Flag reads |
|---|---:|---:|---:|---:|---:|
| Neither | 511 | 1 | 0 | 0 | 256 |
| Pool at 0 | 383 | 1 | 0 | 128 | 0 |
| Mute 8 | 383 | 0 | 129 | 0 | 256 |
| Both | 511 | 0 | 1 | 0 | 0 |

Hold both edits and change the question to AC vs BD. Correct replies
fall to 255. Recompile for AC and reach 512 with 256 reads. On AD vs
BC the corresponding scores are 255 and 511. The common goal changes
which distinctions can be discarded together. Equal accuracy on AB
conceals a wrong answer becoming a missing answer. A continuation
sensitive to silence could reject this trade.

## Geometry

Each edge has a local profile of four source counts on calibration
pulses. A shared normal q cuts this evidence space at q dot counts = 0.
The two signs answer the question. Ties are silent. We chose the three
balanced partitions, with normals (++--), (+--+) and (+-+-). Every
edge sees the same question. Profiles can differ by edge and by flag
state. The hyperplane is in evidence space, not a physical sheet in
the lattice. A branch may forget the flag if both states produce
the same reply, including whether the branch should speak at all.

Following the [hive beat](../2026-12-14/0147-can-moire-route-a-reversed-hive-question.md),
assign each source a quarter-circle bin centered at x. Multiply the
17-cycle phasor by the conjugate of the 16-cycle phasor locally.
The result is exp(i x). Take its imaginary or real component for AB
or AD. For AC take the imaginary component **after squaring each
source phasor before pooling**. AC is orthogonal to both first
harmonic axes. This is a relative phase construction on supplied
source coordinates. On four bins the 16-cycle reference aliases to a
constant. It gives no evidence that spatial interference evolved.

Plain signed counts tie the beat exactly. Adding a quarter turn to
both carriers leaves every local result unchanged. Shifting only one
cuts local transfer successes from 35144 to 11726. A lone shifted
17-cycle carrier scores the same as the slipped pair. The shared
reference rejects common drift. No advantage over direct coding on
stable labels was found.

## What transferred

Reuse the [clockless experiment](1219-clockless.md) with its frozen
writers, subscriptions and labels. Keep detectors without flag gates
unconditional. Combine subscriptions at identical edges. For gated
detectors retain the old suppression rule while projecting each
flag state. Pooling instead projects the combined profile with no
suppression. Muting disables the reader. A global enumerator chooses
between these operations on labelled calibration pulses, maximizing
exactly one correct reply then minimizing consultations. Fixed uses
one set of operations across questions, still projecting the right
normal. Junction allows question-specific changes only at gated
readers. Whole allows other readers to stand down too.

Each cell gives correct replies out of 36864 and flag consultations
across three questions. Pulses are reused across questions. The
original and first extension informed design. The last 24 boards
were collected after choosing the paired comparison.

| Rule | 141–164 | 165–188 | 189–212 |
|---|---:|---:|---:|
| Always read gated sites | 34810 / 3792 | 33696 / 3327 | 35144 / 4869 |
| Locally elide equal replies | 34810 / 3279 | 33696 / 3327 | 35144 / 4869 |
| Ignore silence on equal signs | 34564 / 2528 | 33414 / 2218 | 34550 / 3246 |
| Pool all | 33048 / 0 | 32824 / 0 | 33354 / 0 |
| Fixed | 34810 / 3279 | 33700 / 2928 | 35144 / 4869 |
| Junction | 34810 / 3279 | 33700 / 2831 | 35144 / 4869 |
| Whole | 34810 / 3279 | 33709 / 2350 | 35148 / 4394 |

Only two final boards drove the savings. Seed 195 on AB saved 256
reads. Seed 196 on AC saved 219 and rose from 471 to 475 correct.
On 196 either edit alone scored 384. The other 22 boards tied.
The count excludes the writer, field distribution, switching and
search. No claim about total energy or neural learning follows.
The next missing supplier is local coordination. Can one branch
discover that another will answer without access to the evaluator's
packet identities? A live test would require validated genome changes
and a disconnected volume. The current design search is offline.

## Try changing the question

    python -m library.methods.question_plane --seed 195 --question AB
    python -m library.methods.question_plane --seed 196 --question AC
    python -m library.methods.question_plane
    python -m unittest pandora.test_question_plane pandora.test_clockless pandora.test_question_flow pandora.test_trace_flow

[First extension](../../library/methods/question_plane.json) and
[transfer](../../library/methods/question_transfer.json) store the same
mask format as clockless. To regenerate both use
python -B -m library.methods.question_plane --collect PATH_TO_RIVER_CHECKOUT
with the local sibling files and NumPy described in the clockless log.
All 18 tests passed with CHOMSKY_SCHOOL set to the d1f49856 checkout.
[Exploratory lead](../../debt/pool/2026-12-17-question-dependent-paired-branch-changes-reduce.md).
