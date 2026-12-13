# Can the answer survive a new question?

Assignment #35 hive-handoff. Prediction before running, 12:14 local.
Use the [worked example](1127-workflow-and-hive.md) only for motivation.
Three fresh synthetic pairs (seeds 41, 73, 107), three names per record,
one smaller after time, both runs within 90 ms. Move the improvement
between names without changing row order or totals. Ask the deadline
first, then reveal the name and saving question. Require both exact on
both sides of each swap. Unknown is correct on insufficient evidence.
Compare verdict only, inline rows and a reference reopened after the
question. Measure evidence characters and lookups. Keep the two full
follow-up inputs identical after retrieval wherever possible.

The blind adviser expects perfect reversal with rows. The internal adviser
knows the flash result and binary hive trials and predicts a possible
arithmetic error. I expect the workflow reader to recover all six and
the local Qwen reader to miss at least one amount. After objections both
favoured copying the labeled times before subtracting on a failed pair.
Try that once on the first failing pair. A bad copy implicates reading,
a correct copy with wrong saving suggests arithmetic. Stop after review.

## Execution

The manager coordinated directly. The outside adviser had only the task,
the internal adviser had the worked example and prior binary results.
The Treasurer funded one paired replay, one diagnostic and review.
Three other fresh workflow agents each opened only one supplied packet
then received the second question. Link access was allowed at that point.
The questions were hidden from these readers until their first replies.
The [workflow transcription](../../agent_shelf/information/handoff/workflow.json)
is in case order B R K F T J. Usage arrays are cached input, uncached
input and output from workflow.usage on the individual reader sessions.

The local hive side uses [the dish text reader](../../agent_shelf/dish/words.py),
Qwen3-1.7B Q8 on CPU, greedy, 48 tokens, one record per fresh process.
The harness passes its first answer along. It asks for OPEN or SKIP
on the link arm and supplies the referenced file only on OPEN. This
isolates the reader and a scripted retrieval step. No ring propagation,
learning or autonomous search. The workflow agents see six cases together.
The case letters are arbitrary and visible. Every deadline answer is yes,
so this cannot test detection of a late run. The times are constructed
probes, not new animal measurements or independent model starts.

## Workflow observations

All three readers answered 6/6 deadlines correctly. Verdict alone gave
six appropriate abstentions. Inline and reopened each gave 6/6 exact
answers and 3/3 complete swaps. The linked reader retrieved six files
in one additional batch.

| Packet | Initial characters including question | Extra record characters | Session tokens |
|---|---:|---:|---:|
| Verdict | 423 | 0 | 45,116 |
| Inline | 741 | 0 | 45,428 |
| Link | 507 | 312 | 60,728 |

Characters use LF, excluding tool wrappers. With all six records needed,
links saved 234 characters up front but cost 78 more overall. Separate
sessions, cache states and tool calls confound token differences.
The character comparison describes these packet layouts only.

## Local observations and decision

All 18 deadline answers were YES. Five verdicts produced UNKNOWN.
On J the model volunteered J and 90 ms, the case label and deadline.
Neither identifies the change. It opened 6/6 references. All six final
prompts matched the inline ones byte for byte, so equal greedy answers
are a retrieval check, not independent confirmations.

| Pair and seed | Correct savings in ms | Inline and reopened |
|---|---|---|
| K / T, 41 | Kit 10 / Fox 10 | Kit 10 / Kit 0 |
| F / B, 73 | Pip 6 / Kit 6 | Fox 1 / Kit 2 |
| J / R, 107 | Kit 16 / Bea 16 | Kit 16 / Kit 0 |

Each visible arm scored 3/6 names, 2/6 amounts, 2/6 combined and 0/3
complete reversals. Five choices were Kit. All three pairs include Kit,
so this cannot separate a name preference from other features.

The first inline failure was B. On its pair the planned copy-first prompt
reproduced every row correctly. F now gave Pip 6. B gave Kit 16 for
the same 89 to 83 change. Both named the right creature, only one gave
the right saving. This is semantic scoring of the longer diagnostic
replies. We kept the original scores. Both advisers agree that a correct
copy can precede a wrong answer. The internal reviewer verified the
prompt match and scores. The outside prediction of perfect reversal failed.
I expected arithmetic trouble but underestimated wrong names.

Keep keyed rows for this kind of short handoff. Reopening worked when
the record was available. With a follow-up every time it added work.
The Treasurer advised stopping and keeping copy-first only as a diagnostic.
I agree. No general workflow change. Next, hold names and positions fixed
and give the reader the savings beside each name. Can it select the
right one when subtraction is already done?

## Effort and replay

About seven minutes including parallel work. The local calls took
252.3 seconds including process startup. Verdict, inline and link used
12, 12 and 18 calls (60.28, 74.15 and 99.26 seconds), plus two diagnostic
calls. Through 12:19:38 local, workflow.usage from 12:13:00 for the manager
and six descendants recorded 2,263,808 cached input, 45,450 uncached
input and 7,946 output tokens. This interim count excludes final reporting
and local model tokens. No comparable serial baseline. Record unmatched
with zero credit. All three prior balances remain outstanding.

Run from the root with Python. The default checks the saved prompts,
pair invariants, records and scores. Look for copyF and copyB in the
[raw replies](../../agent_shelf/information/handoff/local.json).
Use --run with the installed dish model to write latest.json separately.
The workflow answers are a transcription. For a fresh workflow replay
give each isolated reader one of summary.txt, inline.txt or link.txt.
Collect the deadline answers, then ask “Who got faster and by how many
ms? Reply NAME NUMBER or UNKNOWN if insufficient evidence.” Allow only
the linked reader to open its references at this point.

~~~powershell
python agent_shelf/information/handoff.py
~~~
