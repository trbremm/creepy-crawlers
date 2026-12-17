# What would count as repairing a wrong use?

Council review at 86107a3fa46735415c60a0542a0f7cc2601af978.
Lookup L10 suggests searching by operation. L200 suggests preserving
the distinguishing question. Oppenheimer consolidate found one current
executive-transfer source, no independent replication. Reproduce at
that revision with python -m oppenheimer consolidate and these briefs.

    python -m oppenheimer brief "How can the executive function school distinguish a pending answer from recovery after wrong object use, and encourage checking at every level?" --role reviewer --compact
    python -m oppenheimer brief "Which paid question distinguishes objects when opposite signals repeat the same split?" --role researcher --compact

Read [the priority replay](2116-executive-transfer.md) first. All 376
late rescues still had the relevant response pending. A second question
led back to [Librarian](../2026-12-14/1008-librarian-finds-the-same-question-under.md).
Complementing a binary answer preserves the same groups of candidates.
Its AC cut preserved total wins while switching winners on 256/768
layouts. Keep paired outcomes by object and role.

## Council advice

Einstein proposed silently repairing the wrong effect in one copy.
Mozart proposed varying delays independently of which object needs
repair. Chomsky would cross object and operation so that changing
sides cannot solve both. Mendel would supply local plasticity and
persistent traces, leaving the choice to inspect and repair to experience.
Cajal would test whether the second observation separates the remaining
possibilities before schooling. Prediction for a balanced three-state
fixture with no other cues: one binary contact and its complement can
identify at most two of three cases. A second informative contact should
separate all three. Check the partition before drawing conclusions.

## Smallest diagnostic

Record an actual wrong use and its physical effect first. From the
same checkpoint create three equal branches with no reset or new goal.
An external fixture sets which object still needs repair before the next
observation. This is a causal probe. Also score unaltered episodes where
the creature itself caused the initial mistake, separately from forced
errors. Use changes a creature can feel, for example a protruding tab.
The intervention itself must supply no sound, timing cue or answer label.

| State after intervention | Touch A | Touch B | Required first decision |
|---|---|---|---|
| Silently repaired | 0 | 0 | Resume |
| A still affected | 1 | 0 | Repair A |
| B affected instead | 0 | 1 | Repair B |

Paper control only. Assume equal priors, perfect binary contacts, fixed
goal, one first decision and no other distinguishing cue. Enumerating
all deterministic decoders gives ceilings of 1/3 without touch, 2/3
with A, 2/3 with A and its complement, 3/3 with A and B. Reproduce in
Python on the three rows in table order.

    from itertools import product
    for codes in [('', '', ''), ('0','1','0'), ('01','10','01'), ('00','10','01')]:
        keys = sorted(set(codes))
        scores = []
        for outputs in product(range(3), repeat=len(keys)):
            choose = dict(zip(keys, outputs))
            scores.append(sum(choose[code] == i for i, code in enumerate(codes)))
        print(max(scores))

A perfect adaptive reference needs five contacts across three cases:
touch A, then B only if A is clear. Always checking pays six. This
bound depends on the promise that both cannot be affected. Include
both as a separate challenge before relying on early stopping. The
complement has a different positive rate than B. For a rate-matched
redundant channel repeat A. For a sensory intervention swap A and B
after freezing learning. A frozen perfect two-contact decoder will
confuse the two repair targets while preserving resume. Relearning the
swap would test a different question.

## What to grow and measure next

Start with two objects and one repair operation, then cross two
operations independently of side and identity. The same object can
need a different action, and a different object can need the same one.
Vary delay and layout separately. Include correct actions and failures
with useless touch. Score decisions and restored physical states, cost
of inspection, unnecessary repairs, time to resume and task completion.
Compare always checking, automatic side switching, blind retry and
matched waiting. Hold out layouts and delay ranges.

Track continuity at a contact, discrimination at a circuit, correction
at an organ and task resumption in a body. Cut the relevant sensory
return at matched cost and check each downstream effect. Correcting a
still pending choice is prevention. Recovery requires the wrong effect,
a subsequent action by the creature that repairs it, and resumption.
An external reset earns no recovery. If matched feedback changes never
change repair choice despite being the sole distinguishing signal,
withhold credit for consequence-guided recovery.

This is an assay design and an exact information bound. No trained
creature, new genome, live repair or new performance lead. The
volume must supply inspection and action. The scorer only observes.
