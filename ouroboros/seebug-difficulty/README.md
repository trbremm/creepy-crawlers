# Is the question harder, or has memory deteriorated?

Use Node and the project Python environment from the repository root.
Run a saved reader on a two-food walk. Switch M to K to try the other cue.
Add --edits W0 E1 W1 to change the experience.

```
python -B -m pandora.bug_play --lesson difficulty-both --cue M
python -B -m pandora.bug_play --lesson difficulty-hard --cue M
python -B -m pandora.bug_play --lesson difficulty-weak --cue M
```

These are frozen readers after practice. Watch the chosen source, arrival
time and next eye signal. Compare with the memory cut. The same saved
reader can walk successfully and still fail some questions.

## Replay

```
python -B -m pandora grow "Distinguish deteriorating memory from increasing question difficulty in Seebug" --body Seebug --test seebug_difficulty --out FRESH_RUN
python -B -m pandora verify FRESH_RUN
python -B -m pandora.seebug_difficulty
python -B -m pandora.seebug_difficulty --intervention
python -B -m pandora.seebug_difficulty --graded
python -B -m pandora.seebug_difficulty --recovery
python -B -m pandora.seebug_difficulty --extend
python -B -m pandora.seebug_difficulty --orders
python -B -m unittest pandora.test_seebug_difficulty
```

Grow uses a new directory. Use ouroboros/seebug-difficulty instead of
FRESH_RUN for verify to check this saved comparison. The following six
commands replay the sensitivity sweep, intervention confidence extension, held questions continuation and [order controls](graded/orders.json) here. The schools can take several minutes.

## What Seebug knows

During 128 ordinary practice attempts the volume records local features
and its first stop or pass preference following successful searches.
Each cue has room for 12 distinct examples. These examples cannot supply
a recalled answer. The current row is applied to those features again
to measure how many familiar decisions have changed. The calibration
period is supplied. An existing mistake may become familiar too.

The school on founder 47 compares otherwise identical copies. On the
fourth attempt one copy limits the M row to unit norm. The volume adds
the difference in successes over the next 24 attempts. The original
school uses 64 pairs, or 3,584 attempts. Only outcomes enter the learner.
Pandora transfers those totals and sample counts to other readers, each
with its own familiar examples. The earlier direction reader still
proposes interventions. The new evidence can veto a cap, including a
repeat, when the measured benefit is zero or negative.

[Crossed comparison](comparison.json) holds total length at 12 edits.
The latest change is either always one step back or moves from 1 to 4,
8 and 12 steps back over four blocks of 24. A separate intervention
mixes 75% of K into M on founder 29. The process never sends a damage
flag or a requested depth to the reader. Each arm gets another 512
ordinary questions. Cut removes the new veto. Reverse swaps the value
of agreement and disagreement. Weak and other use founder 11 with
an existing weakness or an inverted M row.

[Frozen sweep](sweep.json) compares graded interference and reduced
strength under the same observations and random draws. No learning
occurs in this diagnostic. The [confidence extension](graded/comparison.json)
measures the chance of departing from familiar choices and compares
it with the highest mean risk observed during calibration. Another
32 pairs start with half-strength M. This third state can reveal an
earlier loss of confidence. Search depth is measured separately.
[Read the research log](../../log/2026-12-18/1832-seebug-difficulty.md) for the comparison and its limits.

## Why two exams matter

Try --lesson graded-partial or graded-severe. In the first case a
lighter mix of K into M preserved every familiar preference but made
the same preferences less certain. On question 83 the rising error
signal proposed a contraction. The learned check blocked it. The
ordinary exam reached 96/96 compared with 85/96 after disconnecting
the check. Suppressing only the confidence distinction also reached
96/96. The added measurement detected a risk earlier. Its benefit
for action remains unproven.

In [the independent search exam](graded/recovery.json) the same
reader reached just 67/96 after practice. Each item starts from a
frozen checkpoint and uses the same initial random draw before and
after practice. The query requires a sampled search rather than a
deterministic read. [Continued practice](graded/extended.json) tests
another 2048 questions from the same checkpoints.

The [intervention](intervention.json) isolates questions four and
five of the combined damage and depth ramp. Both forks see the same
state, reply and feedback. Exchanging the learned gains suppresses
the first contraction and ends the active cap on the second fork.

On severe damage the three fresh streams from the same checkpoint
scored 80, 80 and 62 of 96 sampled questions with the check. Removing
it gave 21, 80 and 18. All six walks scored four of four. The fresh
streams change the examples as well as their order.
