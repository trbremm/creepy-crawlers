# What must an artist remember to make a useful mark?

A drawing is successful when someone can recover the relationship that
matters for the task. This is a working proposal for Pandora. The same
rock can call for an outline, a map of cracks or a study of reflected
light. Their best first marks need not be the same.

Start with two questions. What may vary without changing the subject?
What must a viewer still be able to tell after the drawing is reduced
to a handful of marks? Give those questions different experiments.

## The proposed loop

Pandora receives a purpose and constraints. Chomsky can translate a
request into a testable distinction, such as a dent versus a bump.
For the first school a human supplies the distinction. An unclear
request stays open. Mendel validates the developmental genome. In
life the volume owns observation, memory, prediction and action.
The hive and evaluator have no votes. These are responsibilities for
a shared drawing organism, not a series of remote model calls.

| Ability | What must survive inside the volume | First intervention |
|---|---|---|
| Intention | Which difference matters now and what may be omitted | Same rock, switch from matching silhouette to explaining relief |
| Attention | Where a measurement came from and what it cost | Swap two sensory addresses with the same set of values |
| Object memory | A persistent surface hypothesis shared by different views | Change light after hiding the first view |
| Uncertainty | Distinguish an observation, an inferred feature and an imagined mark | Repeat an ambiguous view without adding evidence |
| Imagination | Predict what two possible marks will change on paper | Let one candidate close a gap or hide a shallow dent |
| Motor control | Where the pen is and how the medium responds | Change nib width after the first mark |
| Self-critique | Compare predicted paper, actual paper and intended meaning | Omit a commanded mark without telling the artist |
| Communication | Predict which alternatives another observer could still confuse | Use a separate blind reader at a smaller resolution |

The same sequence can recur at the object, patch and stroke levels.
Each proposed intervention has an address, a time and an expected
consequence. A patch can flag conflicting evidence for a larger
region. A higher level can change the goal or spend a look. Start
flat and add a level only if matched evidence and time show an advantage.
The [wing result](../escher/ink/README.md) is a reason for that control.

A minimal state for the next board would separate a stable object
address and three local signs from lamp direction and ink state. Three
binary signs need eight distinct states. With unknown as a third state
at each site they need 27. That is a lower bound on distinctions, not
a recommendation for 27 labelled neurons. Keep a second, disposable
state for imagined ink. A simulated action must not update sensory
memory before actual ink arrives. Test this by changing only the
rehearsal while clamping real observations. Carry addresses and elapsed
time through a restart, then cut one return path and repeat.

For observation, an unresolved physical fact can warrant another look.
For invention, a detail left free can be chosen and then kept consistent.
For a scientific claim, an unknown relation must remain visibly unknown.
A user question is warranted when their intent decides which possibility
is valid and observation cannot resolve it.

## One implemented slice

[Try the small rock](../docs/argiope/play.escher-paper.html#look).
The original rock lesson supplied every tilt. Here three circular
patches can independently rise or sink on an otherwise known relief.
All eight worlds share 221 sites on a 24 by 18 grid. The world supplies
a single five-tone view under the left lamp. The pupil gets only
requested contrast values. Neither a world code nor the right-lit
target enters the sensory port.

1. Pandora grows the validated Cajal branching board and reloads a
   [stopping pupil](../log/2026-12-17/0900-cajal-stop.md) previously
   trained on simulated spring faults. No new training on rocks.
2. Each decision can request a local reading, a sum, or one of eight
   reports. A reading is half plus the left-minus-right tone difference
   divided by eight. The sum reads all three pairs in one command.
   This favours the aggregate instrument if costs are counted by command.
3. Four held sites carry the measurements until the report. The three
   report bits are interpreted as patch signs. That correspondence,
   the support locations, depth magnitude and reconstruction rule are
   supplied. The transfer preserves the ordering of stronger and weaker
   channels. It does not imply a discovered concept of concavity.
4. The decoder reconstructs local tilts. The frozen seed 11
   [Escher contact](../log/2026-12-19/0048-a-little-rock.md) supplies
   the right-lamp motor value at each site. A five-tone press displays
   it. The independent evaluator checks all 221 tones. This experiment
   ends at prediction. There is no self-correction or viewer model yet.

## Evidence and limits

Run from the repository root with the usual NumPy, Node and Playwright
environment. The first command checks fresh process replay. The browser
test checks every interactive report, probe sequence and aggregate tone
error against the offline run on both desktop and mobile layouts.

```
python -m pandora.rock_look
python -m pandora ship build
python -m pandora.check_rock_look
python -m pandora.check_pebble
```

[Recorded rows](../escher/pebble/looking.json) use Cajal seeds 11, 29
and 47 on the same eight shapes at each strength. A score requires
the entire second-light drawing to match. The repetitions are not
independent object families.

| Condition | Strong, out of 8 per seed | Shallow, out of 8 per seed |
|---|---|---|
| Active measurement | 8, 8, 8 | 6, 6, 6 |
| No measurements | 1, 1, 1 | 1, 1, 1 |
| Cut sensory mesh | 1, 1, 1 | 1, 1, 1 |
| Forget earlier readings | 2, 3, 4 | 2, 2, 2 |
| Exchange A and B | 4, 4, 4 | 2, 2, 2 |
| Three fixed contrast signs | 8, 8, 8 | 8, 8, 8 |

A report-only pupil can do no better than one exact shape out of
eight on these balanced indistinguishable outlines. For a shallow
all-raised rock, seed 11 asked for the sum and every local reading.
All three locals were 0.625. It reported the middle patch recessed.
The fixed sign baseline reads each value relative to 0.5 and succeeds.
The evidence exists. The learned interpretation fails. The exact
source of that failure inside the contact remains open.

## Next deciding experiments

First hold one rock and one observation history fixed. Independently
vary contrast gain, common brightness and the aggregate reading.
Compare identical changes at different patch addresses. An unchanged
sign with a changed report isolates a sensitivity worth schooling.
Do not tune the evaluator to the pupils' mistakes.

Then teach a deliberately small act of drawing. Allow one mark or
one look per turn. Show the artist its own paper and let it stop.
Pay for a correct blind judgement of bump versus hollow minus ink
and measurement costs. Compare a fixed three-look pupil, equal-time
local actions, a copy of the input and a pupil without paper feedback.
Alternate tasks where the same dent matters or is irrelevant. Hold out
new patch positions and a lamp direction. If a reader can still answer
after discarding a mark, test whether the artist learns to omit it.
If the pupil corrects a missing mark only with feedback intact, we
have an early case of a drawing guiding its own completion.
