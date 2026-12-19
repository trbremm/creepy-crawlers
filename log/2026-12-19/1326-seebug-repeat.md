## 2026-12-19 13:26 — Is one cap enough to hurt healthy 29?

Prediction before replay, #838, lab 415, base e8d821d68. Expect the
[recorded school](../2026-12-18/1739-seebug-learns.md) to impair healthy
29 more under repeated regulation than after its first cap alone.
If one intervention also loses as much held recall, repetition is not
needed here. If it earns no benefit over blank in the following 24
questions, do not call this a local reversal of a demonstrated benefit.
Preserve the first difference in row size, action and random state.

Intervenability. Reuse the Oppenheimer seebug-learned handoff, the
384-pair donor 47 checkpoint and its blank, exchanged and fixed controls.
Pandora suggested trend windows. They change the regulator so leave
them out. Keep ordinary learning after a single cap. Compare frozen
reader exams at the start and end. No selection on new scores.

### The second cap separated the readers before the answers separated

The original repeated arm reproduced the archived healthy checkpoint
exactly after a fresh process restart at question 24. Scoring the
unchanged starting reader and a frozen copy immediately after question
24 gave 96/96 on each of the two exams at both times.

| Treatment | Caps | Rewards Q25–48 | Rewards / 2048 | Prior / 96 | Unseen / 96 |
|---|---:|---:|---:|---:|---:|
| Repeated | 1031 | 20 | 1257 | 58 | 58 |
| First only | 1 | 19 | 1869 | 96 | 96 |
| Blank law | 0 | 22 | 1970 | 96 | 96 |
| Exchanged returns | 858 | 15 | 1167 | 76 | 68 |
| Fixed pressure | 0 | 22 | 1970 | 96 | 96 |

All question numbers here are one-based. At Q24, K received zero
reward. Two successes in four put it in donor bin 2 (+53 over 29
pairs, summed next-24 advantage). The cap reduced the row norm from
4.973710084 to 1. On Q25 the capped reader emitted no answer and
blank returned [1,1,1] correctly. Random states first differed at Q28,
so the initial difference in answer preceded random stream divergence.

The repeated and first-only copies inherited exactly the same Q24 state.
At Q25 the repeated copy capped again to 1. The released copy reached
1.001614321. Their first differing answer was Q33, [1,0,1] versus
[1,0,0], a loss versus a success. Their post-attempt random states
first differed there too. A change in scan depth consumes a different
number of draws. Later practice is matched on stimuli, not random
numbers. No attribution of the entire gap to a single update.

The positive return belongs to the donor's pooled lesson. One cap
preserved final recall better than repetition here but did worse than
blank over the next 24. There is no demonstrated positive-to-negative
flip on healthy 29 itself. A frozen score of 96 also hides the loss
of 101 practice rewards in first-only versus blank.

### Reproduce

    python -B -m pandora.seebug_repeat_838 fresh.json

[Runner](../../pandora/seebug_repeat_838.py) and [record](1326-seebug-repeat.json).
Python 3.13, Node 22.17.1. From e8d821d68, use the saved school.json
in ouroboros/seebug-learned, old reverse 29, practice 32504, no switch,
exams (32502,21) and (33278,27). SHA-256 over sorted JSON identifies
starting states, the fork, inputs and final states. The JSON retains
each first difference with repeated on the left. Random state was
sampled only through Q96. The exam worker reads without feedback.
The first-only control zeros the transferred gain vector after the
first cap in a separate fork. Only this experimental control imposes
the cutoff. Both continue ordinary one-bit learning.

Pandora supplies histories and grades, Mendel validates the genome and
the isolated Node worker runs volumes/selective.mjs with network
attempts rejected. The supplied learner, four-outcome window, unit
limit, evaluation horizon and school pairing are unchanged. This is
a reader replay, no live body, hardware, runtime model or new donor
school. Codex assisted design, implementation, troubleshooting and
analysis. No other assistant used for this test. Two sparse setup
misses (return-seams.json then fly_field.js) stopped before practice.
Restored the original assets. Lookup L19 cautions against pooling
founders. A single donor and recipient cannot settle generality.

All four original arms matched the archived healthy cap counts, total
practice rewards and both exam score pairs. No verdict. The full Pandora
verification and context rerun, additional independent schools, fresh
worlds, density and jitter, delayed consequences, altered costs, body
and other pool gates remain open. Next compare a single cap against
blank on fresh matched recipients with per-question draws aligned
before interpreting any positive-to-negative reversal.
