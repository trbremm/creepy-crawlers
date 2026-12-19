# Can a familiar memory be false?

Try a saved reader with Node and the project Python environment. Run from
the repository root. Ask about M and then K, or change the touch history
with --edits W0 E1 W1. Watch which food source the walking bug reaches,
the first changed eye signal and the effect of disconnecting recall.

```
python -B -m pandora.bug_play --lesson guard-weak --cue M
python -B -m pandora.bug_play --lesson search-changed --cue M
python -B -m pandora.bug_play --lesson search-changed --cue K
```

## What to look for

The [smallest example](witness.json) has eight successes with the same
choice. Look at learn, cases, changed. After three failures the volume
tries another choice, checks its consequences and changes the projection
of its existing reader. The second loss includes a stochastic silence.
The first local decision was still confident. Check burst for a temporary
run of false negatives and deceptive for a reward source that lies
consistently. The learner cannot distinguish that channel from a real
change. The external grade is never sent back to it.

[Mirrored order](mirror.json) exposes a failure. Passing a wrong memory
can also skip the correct one. In [the bounded search](paths.json) the
volume can try the second and third positions separately. Each of 16
cases starts from a fresh copy. The old answer worked eight times
before its meaning changes in the test. The next three answers were
identical, wrong and above 90% sampled path probability in all 16. The
new choices transferred to a longer prefix and to the mirrored side
in every case. Symmetry is supplied by the existing features. The two
positions were supplied as candidates.

[Frozen sampling](sampled.json) tests 32 draws at each checkpoint.
The eight mirrored cases in each group share draws and a founder.
Immediately after correction the second position was found on 256/256
draws and the third on 196/256. At question twelve those counts fell
to 164 and 64. [Stability](stability.json) tests whether the error
history from the previous decision still matters through question 36.

After a supported correction, clearing only the old four-outcome
window on that cue prevented one later cap per case. At question 36
sampled second-position scores reached 256/256 versus 236/256. Third
position reached 224/256 versus 132/256. The deterministic reader
retained all sixteen corrections in both arms. Try --lesson renew-changed
for the [broader test](renew/comparison.json).

## Replay the comparisons

```
python -B -m pandora grow "Distinguish a familiar confident mistake from a reliable memory" --body Seebug --test seebug_truth --out FRESH_RUN
python -B -m pandora verify FRESH_RUN
python -B -m pandora.seebug_truth
python -B -m pandora.seebug_truth --mirror
python -B -m pandora.seebug_truth --guard
python -B -m pandora.seebug_truth --paths
python -B -m pandora.seebug_truth --transfer
python -B -m pandora.seebug_truth --sampled
python -B -m pandora.seebug_truth --stability
python -B -m pandora.seebug_truth --renew
python -B -m unittest pandora.test_seebug_truth
```

Grow uses a new directory. Verify also accepts ouroboros/seebug-truth.
The remaining commands check the additional evidence in this folder.
Full runs can take several minutes.

The [original comparison](comparison.json) starts from the actual #337
checkpoints. Its before column follows 96 warmup questions. Some
challenges already started during that period. The [guarded](guard/comparison.json)
and [search](transfer/comparison.json) comparisons count the entire
exposure including warmup and give the starting exam before warmup.
All score 768 subsequent questions, two 48-item exams per cue and
four walks for each committed reader. Exam arrays contain correct
item indices. The ordinary reader alone answers frozen questions.

* Weak keeps the old world and an existing wrong association on 11.
* Changed alters M after warmup on 29. K keeps its original meaning.
* Noise denies success on every eleventh trial. Silent sends a zero
  each time. This is negative feedback, not an absent packet.
* Observe, probe and scout permit exploration but omit the deliberate
  projection update. In the first design forced trials could still
  change ordinary learning. Guard and search isolate these trials.

## What was supplied

The genome sets 90% local confidence, three consecutive disconfirmations
of a sampled preference in its own feature group, and three tests per
candidate. The majority rule requires at least two successes. The search
version additionally requires agreement on the tested feature sequence.
Only the latest decision starts a challenge. The volume stores up to
16 feature groups per cue. It can revise connection weights and never
needs a table of desired replies. A new success can reopen a suspended
question. This is bounded evidence about which choice works under the
current feedback, with no independent access to ground truth.

[Research log](../../log/2026-12-18/1847-seebug-truth.md)

In the broader tests reset improved the changed M convention from
24 to 29 of 48 but lost the original weak repair, 35 versus 48.
Keep both comparisons. No default reader was replaced.
