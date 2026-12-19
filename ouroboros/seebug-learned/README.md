# Which mistakes justify weakening a memory?

Run with the project Python environment and Node, from the repository root.

```
python -B -m pandora grow "Do that" --body Seebug --test seebug_learned --out FRESH_RUN
python -B -m pandora verify ouroboros/seebug-learned
python -B -m unittest pandora.test_seebug_learned
python -B -m pandora.bug_play --lesson learned-late --cue M
```

Use a new folder for grow. To replay your own run substitute that folder
in verify. Try learned-weak, learned-healthy, learned-late and learned-fresh.
Switch M to K or change the history with --edits W0 E1 W1.

## What the bug learned

The [school checkpoint](school.json) contains five sums. They count
how many extra successes followed weakening once, relative to leaving
the same memory alone. Both copies keep learning from one-bit rewards.
They start with matching randomness. Their later searches can consume
different numbers of draws. The school resets to the same founder 47
before each pair and varies practice and the starting random state.
There were 384 pairs of 28 attempts in each arm, or 21,504 attempts.

| Successes in last four | Matched pairs | Net successes over following 24 |
| ---: | ---: | ---: |
| 0 | 92 | +438 |
| 1 | 75 | +388 |
| 2 | 29 | +53 |
| 3 | 41 | −307 |
| 4 | 147 | −1,302 |

Pandora copies the sums and sample counts into two other founders.
It leaves the donor's reader and recent experience behind. On each
cue the live volume uses its own last four outcomes. Positive estimated
gain limits the norm of the current row of connections to one. Otherwise
ordinary learning continues. No estimates are updated during transfer.
A blank table and exchanged returns test the contribution of the school.
The fixed arm uses the earlier calibrated pressure rule.

We supplied the question, binary action, local history length, return
horizon and decision by greater return. This is a small learned table in
the volume. The paired school is simulated. The free walks test its
downstream effects. No cells are removed.


## Why the first rule failed

With repeated use, healthy 29 earned only 58/96 against 96/96 for
the blank reader. Weak 11 finished four walks while missing 22
questions. See the [original comparison](comparison.json).

## Try a different measurement

```
python -B -m pandora.regulation_context
python -B -m pandora.bug_play --lesson context-hold --cue M
```

The first command reruns both schools and checks recorded states and
outcomes. Pass an empty output directory to save a new comparison.
The size school separates rows with norm below 2, from 2 to below 4,
and 4 or above. The confidence school also replaces the success count
with the rounded sum of path probabilities on missed attempts. The
new input uses the probability of every stochastic decision along the
chosen search path. It can therefore depend on search length.
The two schools share all 384 training pairs. The counts measure
coverage. Unseen contexts have zero evidence and keep ordinary updates.

See [the schools](context/schools.json), [the comparison](context/comparison.json)
and [the research log](../../log/2026-12-18/1739-seebug-learns.md). The hold case uses
a new stream on an existing founder, with the convention switching
after 699 attempts. Each transfer has 2,048 questions. Scores measure
two cues on 48 histories each. The two exams use depths 21 and 27.

## Did it learn to release?

In the size and confidence schools the only rows encountered during
paired practice had norm at least four. Returning to ordinary learning
after a cap could be entirely due to missing examples. Continue the
same school on rescaled copies of the original 47 reader. Practice 96
additional pairs at each starting norm, 1.4 and 3. These are imposed
strengths. A real recovery trajectory may contain different associations.

```
python -B -m pandora.regulation_context --release
python -B -m pandora.bug_play --lesson release-weak --cue M
python -B -m pandora.bug_play --lesson release-final --cue K
```

[Release](context/release.json) contains the gains, sample counts,
comparisons and live checkpoints. The reverse_added control exchanges
only the new paired returns. The final switch is after 799 attempts
on founder 29. The full context command above includes the continuation
and release runs. The shorter --release route starts from the saved
confidence school.

## What does it cost to keep weakening?

Run `python -B -m pandora.regulation_context --sustained` or replay
everything with the full context command. The first 384 pairs stay
fixed. On the additional 192 pairs only, continue limiting the treated
row through the next 24 attempts. The other copy learns freely.
Interventions after the last answer cannot affect its score. At
transfer the volume still decides each time. The school offers two
extreme policies, which may misprice short bouts.

[The sustained comparison](context/sustained.json) adds a reserved
switch after 611 attempts. Try `python -B -m pandora.bug_play --lesson sustained-test --cue K`.
Each extra school adds 10,752 practice attempts. Read the log for
all failed versions and scope.
