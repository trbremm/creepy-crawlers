# Can Seebug tell when memory is getting better?

From the repository root, with the project Python environment and Node, inspect
the recorded trials or run a simulated walk.

```
python -B -m pandora.seebug_trend --inspect
python -B -m pandora.bug_play --lesson switch-weak --cue M
python -B -m pandora.bug_play --lesson switch-test --cue K
```

Change K to M or add --edits W0 E1 W1. Try trend-weak for the first school.
The walk checks a frozen reader after practice. Switching the cue changes the
memory it asks for. Compare the next eye signal and the reached food source
with the memory cut. The examiner has no vote in steering.

## A decision to inspect

Look at question 7 in the changing school's weak run. On cue M one
confident miss has moved into the older half. The same reply and reward
leave the row norm at 4.5473. Exchange only the learned return attached
to each direction and the norm falls to one. At question 11 an error
is in the newer half. The real reader contracts. It releases at 15
even though the last answer alone was wrong.

## What changed

With the changing school the weak pupil reached 96/96 but switched 304
times. Charging for contraction preserved recall with 28 switches.
The healthy pupil never contracted. On a new reversal the priced reader
scored 89/96. Pooling direction scored 96/96 and reversing it scored
75/96. The experiment demonstrates use of the signal. Its benefit varies.

## Reproduce both schools

```
python -B -m pandora grow "Teach Seebug to recognize whether a memory is improving or deteriorating" --body Seebug --test seebug_trend --out FRESH_RUN
python -B -m pandora verify FRESH_RUN
python -B -m pandora.seebug_trend FRESH_RUN
python -B -m pandora.seebug_trend --price
python -B -m unittest pandora.test_seebug_trend
```

Use a new folder for grow. Verify reruns the original school. The third
command runs the second school and checks existing files or writes missing
ones in the transitions subfolder. Omit the folder to check the second
school here. The price command checks the extra comparison here against the saved
changing school. Runs can take several minutes.

[The cost comparison](price/comparison.json) requires more than one
additional success per pair to justify a cap. This cost was supplied
after observing frequent switches. All learned gains and counts stay
fixed. Try --lesson price-final in the walk command.

## Read the evidence

Each cue has a separate history of its last four attempts. A successful
recall adds zero. A miss adds the probability of the sampled search path.
Compare the newest two values with the older two. Rising error burden is
evidence of deterioration. Falling burden suggests improvement. It is an
estimate that depends on what the bug was asked and which paths it tried.

For each strength band and rounded total, the live volume estimates the
benefit of a cap separately for improving, flat and deteriorating histories.
Each pair takes the same four questions. One copy limits the current row
of eleven connections to unit norm on the fourth update. The volume counts
the difference in successes over the next 24 attempts. A positive sum
supports contraction. Ties and unseen contexts leave ordinary learning
enabled. No pressure rule, switch date or answer label enters those choices.
We supplied the summary, possible actions, scoring horizon and paired school.

[Original school](law.json) has 576 pairs. Pooling each triple recovers
the previous 15 evidence totals and counts exactly. [Changing school](transitions/law.json)
has 192 new pairs with independent conventions for attempts 1–2 and 3–28.
Both use founder 47. Counts are separate from rewards. Never compare raw
sums across different counts as if they were rates.

[Original results](comparison.json) and [changing results](transitions/comparison.json)
compare the signed reader with pooled returns, reversed direction and the
earlier pressure mechanism. Reports give depth 21 and depth 27 scores out of
96, practice successes over 2048 attempts, capped updates, transitions and
whether either cue ended restricted. The directions arrays count exposures,
caps, entries and releases. An isolated fork changes only the mapping of
direction to returns at the same question. Indices start at zero.

See the [research log](../../log/2026-12-18/1801-seebug-trend.md) for limits and decisions.
