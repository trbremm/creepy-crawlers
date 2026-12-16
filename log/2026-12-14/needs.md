# Can Pandora notice what a trial left unanswered?

Prediction before running. A reviewer given the answer should identify the missing
walking test. With only the goal, plan and measurements I expect Qwen to notice
the gap but possibly confuse missing evidence with inability. Require an explicit
distinction between the measured motion and walking. Also try unseen successful,
failed and inconclusive instrument readings. Count false alarms and invented
causes. Three fresh contexts at temperature zero test repeatability only.
Removing remembered needs should prevent linking related ambitions. Removing
the catalog should prevent recognition of an available operation. A plausible
sentence without a corresponding change in choice would weaken the claim.
These are fixed replays, separate from a live test of the underlying body.

## What happened

Fixed records, local Qwen3-1.7B Q8. Three new contexts for each original
case gave the same answers each time. The ordinary reviewer recognised the
missing walking trial 3/3 with the answer supplied. Removing the earlier
review and conclusion left the original goal, selected channel, support
conditions and measurements. In all three blind replies it invented motor
and pose thresholds. It did ask for measurements during walking. Zero of
three cleanly separated motor influence from evidence of walking.

The two pulse cases said “Transmit all 8 pulses”. The reader called both
successes in all three repetitions, including when only three arrived.
Sending and receiving differ. For the pond the instrument was powered on.
The model noticed the missing reading but called this a gap instead of
uncertainty 3/3. No new body simulation or walking evidence here.

A second pass required an exact field name. The reader cited pelvis_x and
asked for its target. The end-to-end import independently produced the same
question and stored it. Checking a coordinate cannot establish a gait. The
instrument reply used a nonexistent field and was refused. Explicitly
requiring receipt made the model choose received and distinguish 3 from 8
in all three pairs. All three shortfall replies echoed the instructions
instead of asking for useful help. The current validator leaves that open.
A correct measurement alone does not qualify the question.

## Does the next decision change?

The first joint decision described a relevant memory but returned ID 0.
Separate JSON decisions initially failed parsing, then still copied 0.
Binding one previous record to a question fixed the reference but the
four-way reader confused sharing and prerequisites. It even claimed the
runtime needed a water temperature measurement. The final version asks
whether the two needs are the same before considering dependency direction.

The compute example supplied identical need text for different goals.
With both inputs the local reader linked memory 11 and chose pandora.it.
Without previous memory it chose the same supplier. Without the registry
it still linked memory 11. With both absent there was no choice to make.
These are exploratory cases used to change the prompt. They do not establish
general association or the ability to discover a new capability.

[Individual runs](../../pandora/results/needs-study.json) ·
[Reader](../../pandora/introspection.py) · [Study](../../pandora/needs_study.py)

~~~powershell
python -B -m pandora.needs_study --baseline
python -B -m pandora.needs_study --once
python -B -m pandora.needs_study --receipt
python -B -m pandora.needs_study --links
python -B -m unittest pandora.test_needs
python -B -m pandora.check_needs_ui
~~~

The saved replies precede the echo guard. The controls use the current
validator. Prior failed variants are preserved in the results. The host
supplies retrieval, prompts, grouping by goal, priority, evidence checks,
record binding and storage. The reader supplies the question, nominated
field, proposed relationship and supplier. The browser test uses a fixture
to exercise controls. Also checked the saved live appeal on the delivered
page in Chrome at 1280 and 390 pixels.


## A dependency that points both ways

The two-question reader said the pond and computer needed different
skills but still nominated the pond as a prerequisite. Swapping the
two records also returned "requires". The direction stayed fixed to
the input slot. The final host check rejects that link and preserves
both answers. See shared_then_order and reversed_control in the archive.
This prevents that particular error from changing the backlog. A
consistently reversed false explanation could still pass.

The first live backlog entry was made from the fixed toddler replay.
The local shortlist returned six general operations and the model chose
none. This is a bounded word search. An overlooked supplier remains
possible. The next comparison worth trying is whether a name change
alone hides a useful part when the measurements stay identical.

