# Can the volume find which branches need each other?

Owner goal: Keep growing! Can the volume discover for itself which branches need to coordinate and which details to keep as the top-level question changes?

Prediction before running at 31823d73. Intervenability and composability.
Lookup on local coordination and plasticity found no combined part.
Reuse clockless.sample, the question-plane contrasts and L201's paired
edits. The confluence study on b1bcab35 found that the last edge
could identify a source. Test a harder anatomical intervention by
holding paths fixed and changing only the question. Chorus valve
measures local outgoing traffic. Use directed contact counts here.

Supply four afferent channels during development only. No questions,
target answers, reader positions, flags, packet labels at test, or
selection of winners by an evaluator. The genome supplies short-range
plasticity, excitation and lateral inhibition. Only sites at least
three steps from every inlet can emit. Predict that a mixed junction
can carry one question and fall silent on another, releasing upstream
branches. Require a physical join of two differently dominated branches
and a change in which sites actually emit on the same held-out paths.
Count missing and duplicate replies as failures. A fixed end-of-path
reader, fixed inhibition and no inhibition are rivals. Check whether
site savings cost correct answers relative to preserving identity.
Try seeds 189-212 for comparison with the last experiment and reserve
213-236 for transfer. Keep the prior global search separate because
its sensors and training privileges differ. This is an isolated
volumetric assay on replayed traffic, not a behaviour request.
## Failure and second prediction

On 213–236 the direct return gives 14811/36864 correct, 19611
multiple, 2424 missing and 18 wrong. Identity-only gives 15408,
frozen shunts 13269, removing inhibition 157 and a privileged
terminal marker 27671. The first test failed as a complete receiver.
Seed 213 inlet A modal path, X for output, dash for shunted and
dot for no drive, gives ......X...----X...X.--X...------X .
A path can leave and reenter a reporting region. Lookup on refractory
waves offered no part. Permit inhibition to travel back over multiple
strong local bonds through silent sites. Predict fewer duplicates.
Compare a privileged first reply and the original one-hop return.
Record the cost in missed replies if a pulse turns away. Use previously
unseen boards 237–260 for the follow-up.

## One shared return, two branches

[School](../../pandora/branch_school.py) · [genome](../../mendel/branch_field.py)
· [volume](../../volumes/branch_field.py) · [results](../../pandora/results/valves/branch-fields.json).

On seed 240 the modal C and D walks each occurred 127/128 times.
These are the observations on those two paths. Other paths on the
board still failed. The inlet traces at (2,6,-4) were [0,0,2,2]
after eight interleaved pulses and [0,0,4,4] after sixteen. The
switch was absent at eight and present at sixteen, matching the
supplied four-contact threshold. At 512 the counts were [0,0,128,127].

* Ask AB vs CD. Both paths give one negative reply at (0,4,-1).
* Ask AC vs BD on the same walks. C gives a positive reply at
  (2,7,-4), D a negative reply at (2,6,-5). The shared site stays quiet.
* Return to AB and block only the returning current at (2,6,-4).
  Both upstream sites now emit negative replies. Restore the current
  and both fall silent. No weight updates occur between questions.

The observer takes the most frequent test walk per port, breaking
ties by first appearance. Require two different inlets with one
correct event each at a shared site for one contrast and one correct
event each at distinct earlier sites for a separating contrast.
Trace inhibition from both earlier sites to the same active contact.
Block its return, require both to fire correctly, restore and require
both silent. This strict witness occurred on 189, 190, 212, 234,
240, 253, 254 and 258. Only the last four are from the fresh set.
The witness tests a mechanism. A shared pair alone does not qualify
an entire board. On seed 240 the full AB run still had 127 multiple
and two missing responses out of 512.

## Supplier boundaries

Pandora presents the fixed input walks and scores the outputs.
Mendel validates a versioned threshold, clearance and return range.
The lattice starts empty. Each development pulse deposits one
inlet-specific trace along the adjacent contacts it visits and
strengthens the traversed directed bonds. This gives the tissue a
supplied chemical distinction between inlets during development.
No question, answer label, writer location, branch assignment or
search enters the growth process.

Every test contact gets only a lattice location. A uniform signed
question specifies the two groups. Each site with adequate exposure
and clearance can emit if its supported traces agree. An outlet that
carried over half its visits can receive a same-sign inhibitory return.
The return travels one physical bond per iteration through silent
cells, up to 16 bonds including the last contact. All activity settles
before testing. The response is computed locally on contact. Changing
the contrast changes the shared field. This changes which distinctions
are expressed, without deleting the original traces. The learning and
inhibition laws are handwritten. The volume learns contact strengths
and inlet mixtures. It did not invent the laws or ask its own question.

This is an isolated sparse 3D field with plasticity on fixed river
traffic. There is no live body, action feedback, planner or model in
the loop. Path generation and the older centrally selected readers
are comparison fixtures. The collector reconstructs the old boards
and checks 189–212 exactly against their prior records. Only the
walks and inlet locations enter this assay. The previous central
[whole-circuit search](https://github.com/trbremm/creepy-crawlers/blob/e916f3e55bf6abf97cde2f9e2b88ffc2acce7796/log/2026-12-17/1230-question-plane.md) scored 35148/36864
on 189–212 versus 30453 here, with different sensors, budgets and
selection privileges. No replacement claim.

## All paths, including failures

Correct single responses across three contrasts on 512 held-out
walks per board. Each column has 36864 questions. Paths are reused
across questions. Totals are descriptive, not independent samples.

| Mechanism | 189–212 | 213–236 | 237–260 |
|---|---:|---:|---:|
| Learned bonds with return | 30453 | 30809 | 30889 |
| Return limited to one hop | 15626 | 14811 | 15824 |
| Keep inlet identities separate | 30804 | 30812 | 32841 |
| Hold inhibition from preceding question | 22791 | 24128 | 22581 |
| Rotate six contact strengths one slot | 460 | 162 | 787 |
| Remove inhibition | 443 | 157 | 645 |
| Only inspect final site | 24952 | 27671 | 24698 |
| Keep first eligible reply | 35595 | 35660 | 36342 |

The last two controls use path boundaries from the observer. The
first-reply control bypasses inhibition and stops listening after the
first eligible drive. It won on every fresh board. Refusing to let
mixed sites answer won on 15 fresh boards, tied on six and lost on
three. The adaptive return beat frozen inhibition on 21 and tied on
three. It beat one hop on all 24. Across the final set it produced
2773 multiple replies, 3141 misses and 61 wrong single replies.
This is evidence for coordination with a cost. A useful next test
is whether local refractory activity can prevent repeated replies
without a privileged boundary or suppressing a second nearby pulse.

## Replay

    python -m pandora.branch_school --seed 240
    python -m pandora.branch_school --save replay.json
    python -m unittest pandora.test_branch_field pandora.test_question_plane pandora.test_clockless pandora.test_question_flow pandora.test_trace_flow

[Stimuli](../../pandora/branch_paths.json) encode the six directions
in the order +x, -x, +y, -y, +z, -z. The 1024 indices select 128
development walks per inlet followed by 128 held-out walks per inlet.
They are interleaved by port for growth. Identical test stimuli are
counted once with multiplicity because testing writes no memory.
For the original generator and upstream tests, check out e916f3e5 separately.
To regenerate the fixture there run python -B -m pandora.branch_paths
PATH_TO_RIVER_CHECKOUT with the same sibling sources and NumPy as
[clockless](https://github.com/trbremm/creepy-crawlers/blob/e916f3e55bf6abf97cde2f9e2b88ffc2acce7796/log/2026-12-17/1219-clockless.md). Those local files are needed only
for regeneration.

All 22 targeted tests passed with CHOMSKY_SCHOOL set to the d1f49856
checkout. The [isolation test](../../pandora/test_branch_field.py)
executes only the two source modules in fresh isolated Python
processes with site packages disabled. The audit hook rejects network,
process, unrelated file and non-runtime import attempts. No attempts
were recorded. For the four new switch boards, restart after 237
pulses and after 512 reproduced every final cell and event across
all three questions. The checkpoint stores developmental state.
Reapply the question after loading. [Verification lead](../../debt/pool/2026-12-17-learned-river-contacts-change-shared-versus.md).
