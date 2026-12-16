# When should an explorer revisit a rejected parent?

[Prediction](TRACE-PREDICTION.md) · [Earlier branch experiment](BRANCH.md) · [Frozen memory](trace-frozen.json) · [Scores](trace-results.json)

On design life 24203 the explorer had already tried exactly the same
five recipes. Offering a two-sample window to the rejected founder instead
of the material winner lowered eventual mean error by 4.345 mm/s².
Offering a three-sample window raised it by .925. Both decisions looked
identical at the explorer's address 000. It knew how the previous edit
had gone, but could not see which edit was coming next.

## Frozen results

Mean vector error in mm/s², lower is better. Each column covers four
new design worlds and twelve separate exam worlds. Every arm uses six
measurements, including the original recipe, except the parent alone.

| Where the second structure goes | Motion | Source memory |
|---|---:|---:|
| Parent alone, no search | 21.587 | 27.757 |
| Material winner, empty memory | 12.796 | 27.688 |
| Always founder | 13.488 | 24.814 |
| Founder if it retained either strength | 12.928 | 25.536 |
| Unconditional historical mean | 12.796 | 24.814 |
| Two comparisons only | 12.796 | 25.536 |
| All three comparisons | 12.796 | 25.536 |
| Shuffled historical credit | 12.796 | 26.282 |
| Other school's history | 12.796 | 27.688 |
| Shift memory by one address | 12.796 | 27.688 |
| Uniform alternatives plus founder | 11.739 | 21.713 |

**Memory.** The trace improved over empty in all 12 lives. Full-cue
error fell from 25.028 to 22.346 and incomplete from 30.347 to 28.726.
Address 100 fired on 36 of 96 panels in just two of four design lives.
It changed 18 selections, all improvements averaged over exam lives.
The other 18 tied. Yet the explorer missed opportunities at the previously
unseen address 000. Always returning to the founder beat the trace in
seven lives and lost five. The parent still has the best full-cue error
at 15.942. The balanced judge allows that regression. These results do
not qualify a replacement under Horizon II's protected content criteria.

**Motion.** All 1,200 decisions stayed with the material winner. History
tied the empty control on every world. A negative decision at every
address also means the rotation does not test localization on this task.
Uniform search won on all twelve worlds in both schools.

**Verdict.** No general advantage over the simpler controls. The third
comparison never changed a decision relative to two. The proposal-identity
blind spot above is a post-test observation. The preferred recipient
reversed with the next edit in 3 of 48 memory prefixes and 25 of 240
motion prefixes, using mean exam error and excluding ties. These prefixes
share histories. Next test whether remembering the proposed operation
helps beyond remembering the strengths alone. No reselection here.

## What is remembered

The [plastic explorer](../PLASTIC-SEARCH.md) remembers where a recipe
sits. This experiment asks whether an explorer can also remember *how
two candidates differed*. It uses a small offline table by design,
separate from the brain. The ordinary volumetric tissue still learns the
forecast correction or paired experience on every trial.

The first four candidates are the founder and three material edits.
Give the best of those four a structural edit. After these five measurements
the explorer can read three comparisons.

1. Did the founder beat the material winner on ordinary traction or full cues?
2. Did it beat the winner on limited traction or incomplete cues?
3. Did the first structural edit lower the winner's average error?

The bits point to a count and total. Each past comparison contributed
the change in held-out error when the second structure was offered to
the founder instead of the material winner. Negative totals send trial
six back to the founder. Empty entries and ties stay with the winner.
The evaluator simply chooses the lowest mean error of the six, breaking
ties in grid order. The three questions, proposal grammar and sign rule
are supplied. Experience supplies the stored effects.

This is privileged historical feedback. [Training](../../pandora/horizon_trace.py)
uses both sides of the prior branch experiments and their former exam
outcomes. That costs more experience than a lone six-trial search. The
budget comparison concerns the new proposals only. No new exam feedback
updates the explorer. The histories are specific to each school. The
cross control exchanges them.

Of eight possible addresses, four were occupied for motion and two for
memory. Only memory address 100 recommended the founder. It came from
12 correlated panels in two design lives. The mean historical change
was −2.727 mm/s². No historical motion address recommended a return.

## How to check it

[Motion](trace-motion.json) uses the Horizon I rotated angle challenge.
[Memory](trace-memory.json) uses new 500-tick closed-loop fine lives,
with midpoint reloads and network-blocked twin checks. All siblings
receive identical histories per life. After 18 writes the evaluator
prompts the first 15 episodes using transplanted resting material. Design
omits the oldest sample and the exam averages the other five single
omissions. Scores are isolated vector errors. No learned table supplies
motor commands. New seeds use familiar dynamics and contact geometry.

[Mendel](../../mendel/horizon_branch.py) enumerates matched proposals.
[Pandora](../../pandora/horizon_trace_check.py) exposes the first five
scores to the explorer through a dictionary. The paired evaluation then
checks both possible continuations. [Motion panels](trace-panels-motion.json)
and [memory panels](trace-panels-memory.json) retain each decision.
The shuffled control averages over 100 permutations of historical credit.
The rotation shifts each stored entry by one address modulo eight while
keeping the measurements fixed. The uniform baseline averages exactly
over all five-alternative subsets plus founder.

Run from the root with assertions enabled. The middle two commands
regenerate the simulations and can be skipped for an archived replay.

    $env:OPENBLAS_NUM_THREADS=1
    python -m pandora.horizon_trace --verify
    python -m pandora.horizon_trace_trials motion --verify
    python -m pandora.horizon_trace_trials memory --verify
    python -m pandora.horizon_trace_check --verify
    python frankenbolt-horizon/transfer/trace_audit.py
