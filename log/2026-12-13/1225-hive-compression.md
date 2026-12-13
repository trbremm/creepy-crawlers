# Does a shorter record make the next question easier?

Prediction before running #38 hive-compression. [3Blue1Brown on cross-entropy](https://www.youtube.com/watch?v=GlYgs6v2YfU)
suggests testing how well a prediction can shorten a lossless description.
[Handoff #35](1214-hive-handoff.md) motivates a separate test of whether
the reader can use it. Treat the old cases as exploration. Freeze the
same local weights. Use one combined prompt for 6 old and 6 new records
(three fresh seeds, winner moved with fixed row order). Measure exact
winner and saving, absolute finish, joint answer and complete swap
pairs. Compare raw rows, keyed savings, start plus keyed savings.
With no start require UNKNOWN for finish. I predict visible savings
help winner and amount but moving subtraction to the finish hurts there.
A perfect fresh reconstruction by the local reader would change my mind.

The blind adviser expects lossless parity unless subtraction interferes.
The project adviser expects trouble reconstructing the finish. After
exchange both caution that wording and length vary too. Both propose
moving just the start. Shift it by 5 ms on the first fresh compact
record. Only the finish should change. Stop after 36 calls and this
diagnostic. Compare a reversible code for the timing values with literal
storage, and check a shifted collision for the savings-only message.

### Additional check prompted by the source labels

The original flash JSON shows that 0, 1, 10 are exposure conditions
inside each seed. The 11:27 note mislabels that axis. Before coding,
predict that copying the same condition across seeds will compress the
18 actual alarm times more than copying a neighbouring condition within
a seed. Both pay for six literal starts and twelve flags. Shuffle only
the condition labels within seed 67 (exchange 1 and 10) to challenge
that advantage. This is post hoc explanation of a visible table, with
no fresh model training or inference.

### Format diagnostic before rerun

17/18 fresh answers contained multiple lines. All 18 missed the full
contract even scoring the first line. This obscures all three reversals.
The Treasurer allowed a diagnostic for that case. Use the same prompts
and weights, restrict generation to one three-letter name, a number,
then a number or UNKNOWN. This forces a guess for the saving. Retain
only if it recovers a full fresh swap. Preserve primary scores separately.

## One record, two ways to predict it

The [source](../../cog/results/learn_close.json) and
[generator](../../cog/check_learn_close.cjs) identify three seeds, each
with 0, 1 or 10 examples at 89 ms among 200 short gaps. In that order
maximum alarms were 81, 90, 90 ms and percentile alarms were 81, 81, 90
for **each** seed. Earlier alarm is not automatically better. I corrected
the 11:27 example. Its proposed synthetic swap and #35 remain synthetic.

Encode 18 integers in 0..127. Each predictor uses six groups of three
values. Pay seven bits for the first in each group. Send 0 for a repeat
of the preceding value, otherwise 1 and seven literal bits. Decode and
assert equality. The receiver knows the axes, order, predictor and code.
These are payload costs, excluding a shared schema and program.

| Table | Literal | Previous seed, same exposure and policy | Previous exposure, same seed and policy |
|---|---:|---:|---:|
| Recorded | 126 | 54 | 96 |
| Swap labels 1 and 10 only for seed 67 | 126 | 82 | 103 |

The 28 extra bits are four exceptions. One wrong label exchange breaks
agreement on entry to seed 67 and exit to 109 for two percentile cells.
This is a clue for checking labels when agreement is expected. Genuine
variation can do the same thing. These policies and stimuli were designed
to agree across seeds. No general anomaly detector has been trained.

## Frozen local reader

The [replay](../../agent_shelf/information/compression.py) calls the
existing routing collector with dish Qwen3-1.7B Q8, greedy, no prompt
cache, 12 generated tokens maximum. The reader receives text, never
the binary stream. The experimenter computes the savings. This tests
a reader in isolation, not a learned compressor or a circulating hive.
Changing the question and output cap precludes direct score comparisons
to #35. The three fresh pairs are A/C, D/E, G/H.

| Six fresh inputs | Record characters | Full prompt tokens | First line names correct | First line name and saving correct | Strict triples |
|---|---:|---:|---:|---:|---:|
| Raw | 312 | 542 | 2 | 0 | 0 |
| Savings | 200 | 466 | 3 | 3 | 0 |
| Start and savings | 320 | 514 | 2 | 2 | 0 |

Counts of prompt tokens come from local server prompt evaluation. The
reversible text was longer in characters but shorter in tokens than raw.
All 18 old cases also missed strict scoring. First lines can simply copy
the first creature. Multiple rows and the output cap obscure interpretation.
Zoe saving 7 ms can mean 80 to 73 or 85 to 78. The savings-only records
are identical. A scripted decoder reconstructed every compact table.
The unforced local reader listed the same three savings under both starts.

## Review and stop

Under the one-line grammar, raw and compact each scored 0/6 strict.
Savings scored 2/6 including the required UNKNOWN, a different target.
No arm recovered both sides of any fresh swap. The compact response
changed from Zoe 7 700 to Zoe 7 85 where 73 and 78 were needed. The
grammar fixed layout but forced guesses. Drop it as a fix. Neither
length nor subtraction alone explains these failures. Both advisers
limited the positive conclusion to the archived coding result.

The manager coordinated with a blind information specialist, a project
specialist and the Treasurer. The Treasurer supported the bounded format
check and advised stopping after it failed to recover any pair. Agreed.
The unexpected return was finding the mislabeled dimension. Next test
whether a reader can select the right axis on a new table where the
repetitions sometimes run across conditions instead of seeds. Charge
a bit to signal which predictor was chosen. Test the choice on withheld
entries before treating it as evidence of generalization.

About seven minutes elapsed. 37 primary local calls took 161.7 seconds
and 19 diagnostic calls took 79.5 seconds. Session counters for manager
and three advisers from 12:24:10 through 12:30:40 local showed 2,978,432
cached input, 76,061 uncached input and 9,521 output tokens excluding
final reporting and the local model. Unmatched, no serial credit. All
three prior ledger balances remain outstanding.

Replay saved traces and verify both decoders from the project root.
Append --run to either command for a new timestamped local run with
the installed dish model. The first 18 primary responses are the old
cases. The remaining 19 include the shifted baseline.

~~~powershell
python agent_shelf/information/compression.py
python agent_shelf/information/compression.py --format
~~~
