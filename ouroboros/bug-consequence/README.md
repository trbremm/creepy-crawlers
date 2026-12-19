# Which food does Seebug approach?

Use Python with NumPy and Node 22.17 or compatible from the repository
root. The same eight-legged Seebug A walks in the same scene. Only
the question or its childhood changes. No hosted model is needed.

```
python -B -m pandora.bug_play --cue K
python -B -m pandora.bug_play --cue M
python -B -m pandora.bug_play --lesson reverse --cue K
python -B -m pandora.bug_play --lesson shuffled --cue K
python -B -m pandora.bug_play --cue K --edits E1 W1 E1 W1
```

Source 0 is on the positive lateral side, source 1 on the negative.
For the ordinary pupil K asks for the most recent touch that changed
the two contact lights. M asks for one that left them alone. Reverse
training exchanges those meanings. The recalled triple gives both
previous lights and which contact was touched. Three nulls mean no
answer. A missing arrival means neither source was reached in time.
Try a different trial with --seed 29 or --seed 47. Founder 11 also
has --lesson budget and --lesson temporary for the weaker reverse
pupil. The external judge prints the expected reply for inspection.
The moving brain never receives it.

## Reproduce

```
python -B -m pandora grow "Use consequence-trained recall in Seebug" --body Seebug --test bug_consequence --out FRESH_RUN
python -B -m pandora verify FRESH_RUN
python -B -m pandora verify ouroboros/bug-consequence/live
python -B -m unittest pandora.test_bug_consequence
python -B -m pandora.bug_consequence FRESH_SCHOOL
```

The grow route uses the twelve frozen school files here and runs the
live comparisons. Replay checks every saved measurement and trace
digest. The final command independently trains the twelve pupils.
Compare its JSON with this directory. The one-pupil follow-ups are
separate. To rerun them from a Python shell in a new school directory
use the following with FRESH_SCHOOL pointing to the new files.

```python
from pathlib import Path
from pandora import bug_continuation as study
study.LAB = Path("FRESH_SCHOOL")
study.run()
study.contrast()
study.budget()
study.temporary()
```

The [research record](../../log/2026-12-18/1511-bug-consequence.md) separates the old
reader, the new question learning, the tactile port and the walking
experiment. The simulator is local, with no hardware connection.
Use the original arm or remove the optional recall drive to restore
the ordinary Seebug. No existing checkpoint was replaced.
