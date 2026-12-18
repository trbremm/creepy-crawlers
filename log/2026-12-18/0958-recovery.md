# Can Pandora avoid repairing an answer that already works?

#296 starts at fe993cac. L209 and Pandora growth's joint repair control
expose a blind spot. The earlier learner stops probing above a known
failure. Test actual reviewed routes in disposable stores. Prepare a base
phrase and a second validated route requiring two or three word changes
together. Also try the second phrase with a different supplier and no
second phrase. Add case and space changes. Check the original three
operations too. No real selection history, model, dispatch or live edits.

Before runs predict the old rule loses the restored route. Challenge
combinations of changes implicated in failure. Retain the smallest set
of coordinates that separates known outcomes and grow it on contradictory
evidence. Freeze that description before a second vocabulary. Compare
the original rule, numeric-order sampling at equal cost and full truth.
Count unnecessary edits as well as successful minimum repairs. Test
restart on a third vocabulary and test whether a contradictory observation
can reopen a stale rule. An unseen cancellation can evade a bounded
challenge. Include an adversarial hidden exception to make that visible.

## Follow-up after first sweep

The single-route fixture concealed a synthetic exception at mask 9,
the first unprobed changed-word case. The first contradictory observation
changed confident 31/32 into 19 answers, all correct, with 13 unknown.
Predict another cycle can recover all 13 by probing newly separated
states. Check how much it costs and retain the original miss. Try a
reduced budget that fills the smallest projected table without stressing
ignored coordinates. Compare its accuracy and cost before recommending
the extra probes. Verify actual undo responses in disposable copies.

## Results

Run python -B -S -m pandora cognition FRESH_FOLDER --recovery, then
append --verify in another process. [Try the cases](../../pandora/COGNITION.md)
or inspect the [report](../../pandora/recovery-study.json).
The revised reader keeps the smallest set of input coordinates separating
observed outcomes, with numeric tie breaks. It fills the projected table,
then tests the omitted bits together and refits when evidence disagrees.
The reduced reader stops after filling. Both retain all raw observations.

| Operation | Old correct | Revised correct | Numeric order | Old probes | Revised probes | Reduced probes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pair | 28 | 32 | 32 | 7 | 18 | 11 |
| Triple | 28 | 32 | 32 | 7 | 18 | 11 |
| Different destination | 32 | 32 | 32 | 7 | 18 | 11 |
| Single route | 32 | 32 | 32 | 7 | 18 | 11 |
| Original phrase | 32 | 32 | 24 | 10 | 14 | 11 |
| Menu | 32 | 32 | 32 | 6 | 32 | 17 |
| Analogy | 32 | 32 | 32 | 17 | 32 | 32 |

The four new studies use reviewed corrections on invented phrases, with
two capitalization and spacing changes beyond the three word changes.
Tool identity matters. A reply pointing at pandora.it cannot satisfy a
pandora.learn request. The menu producer is supplied. Every score is
out of 32 on different words with the same structural setup. The cold
third vocabulary matched. The reduced reader also got all cases right
in the main grid. Numeric order uses the revised probe count and same
projection algorithm. It tied on the new studies. Thus neither the full
budget nor active order was necessary for those results.

Eight unnecessary edits disappeared. Across all seven operations, the
revised reader preserved all 45 working inputs and restored the other
179 on disposable copies. No smaller unit-cost undo worked on the measured
grids. These are isolated replayable calls. Nothing was executed through
the recognized destination.

The separate hidden exception is an artificial truth-table intervention
selected after observing probe coverage. It is not a measured tool failure.
After revealing the exception, reopening asked 13 more questions, reaching
32/32 with all 32 cells measured. This example rules out universal coverage
from limited checks. Compare costs of delaying a judgement versus requesting
evidence at the exact intended use next. A repeated address producing
different results still needs an independent supplier check.

Run python -B -S -m unittest pandora.test_cognition_recovery pandora.test_cognition
and python -B -S -m pandora growth check. Nine cognition tests and 14 growth
checks passed. Includes all 256 three-bit Boolean functions for minimum undo.
The new tests use a distinct filename after restoring an unrelated Bluetooth
test file unchanged. One Codex-assisted task including coordination, zero
GPT-free, nine unassigned at this revision, other help and turns unknown.
No trend comparison. Local Python and Node, isolated stores, no model
or personal data at runtime, no independent qualification.
