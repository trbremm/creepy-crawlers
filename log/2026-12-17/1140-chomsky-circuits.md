# Can Chomsky feed scalar circuits on unseen combinations?

Prediction before running on cb4ea024, issue #612, codex:card612. Composability.

I predict all three saved pupils will reproduce the 41 baseline trees, typed programs and 286 values each, including 54 errors with reversed implication, and pass fresh nested and malformed tests. Following lookup's L11, test two kinds of local difficulty separately. Remove shift (17, opening parenthesis) and reduction (8, &) from every pass of the same shuffled school. Expect losses at those cells, intact performance elsewhere. Exact trees with wrong programs or values would shift attention downstream. Reuse Pandora's isolated exam, Mendel growth, f79638e9's adapter and cff65685's validated scalar genome.

The volume chooses actions. Supplied grammar transitions and stack, type checker,
register storage and gates remain fixed. This is an offline parser experiment.

## Result

Each saved pupil matched the pinned [offline comparison](https://github.com/trbremm/creepy-crawlers/blob/f79638e9/pandora/compiler_circuits.py)
on 41 concrete trees, 41 typed programs and 286 values. Each matched another
12 nested trees and programs and 85 values, then explicitly rejected all
10 malformed strings at the reference token index. Reversing implication
spoiled 54 baseline and 29 fresh answers per pupil.

| Practice | Exact trees / 53 | Exact programs / 53 | Correct / 371 planned | Rejections at index / 10 | Reversed errors among evaluated |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full, each seed | 53 | 53 | 371 | 10 | 83 |
| Withheld, 11 | 30 | 30 | 191 | 8 | 40 |
| Withheld, 29 | 30 | 30 | 191 | 8 | 40 |
| Withheld, 47 | 37 | 37 | 243 | 8 | 61 |

Every evaluated value was correct. Missing values had no completed parse.
All six arms matched the entire trace on the 30 valid and eight malformed
cases avoiding both decisions. Every discrepancy began at an omitted cell.
All three new pupils got 448/448 on the final practice pass.

Try changing `!(p -> q) == (q | (!r == p))` to
`!(p -> (q)) == (q | (!r == p))`. The extra parentheses preserve the
truth table but require a shift at state 17 on step 8 (zero based).
Seed 11 tried to accept prematurely, 29 rejected, 47 shifted.
Only 47 completed all seven valid shift-only cases. At state 8 before
`&`, every withheld pupil rejected instead of reducing an identifier
(action 15). This lost all 14 reduction-only and both mixed valid cases,
plus two malformed traces whose true error lay later.

Post hoc check prompted by seed 47. Before practice, direct frozen probes
of the shift cell gave actions 2, 13 and 3 respectively. Seed 47 changed
from 3 to 1 without direct practice there. Nearby cells can update shared
weights. This single success leaves open whether the change was useful
structure or chance. The seven cases reuse one decision. A reviewer could
rotate the omitted pair across states with different neighbours.

## Reproduce

From the branch containing this entry (base cb4ea024), with Python and
Node supporting the permission flag (tested Node 22.17.1), run

    git fetch origin codex/consolidate-branches-1217 codex/pandora-toy-pipeline
    python -m pandora.chomsky_circuits
    git diff --exit-code -- pandora/chomsky_circuits.json
    python -m unittest pandora.test_chomsky_school

The [runner](../../pandora/chomsky_circuits.py) loads fixed Git objects
f79638e9 and cff65685 in temporary storage and checks the original truth
tables. It uses the [existing school](1102-chomsky.md) checkpoints and
fresh births with the same seeds and order, deleting both rows on all 26
passes. The cold probes use a separate frozen practice job with dummy
feedback. Each exam starts a restricted offline worker with only the board,
saved state, token IDs, rule shapes and transitions. No labels, formal
action table, hive, message delivery or source evaluation enter the exam.
The host lowers each returned tree and independently lowers the reference
tree with the same checker. It compares instructions, inputs and result
register, then runs the pupil program through validated scalar circuits
against the ordinary evaluator on every Boolean assignment. Shared
lowering bugs could escape. The new strings were absent from the old
corpora. Malformations are lexical tokens arranged in invalid syntax.

[Evidence](../../pandora/chomsky_circuits.json) groups cases by cells
visited in reference traces. Failure keys index the source list from zero.
Each first difference records step, state, token, expected and actual
action. Both runs matched on summaries, failures and transcript hashes.
Nine school tests passed. One density, bounded grammar, isolated live
parser on fixed inputs. [Independent review pending](../../debt/pool/2026-12-17-chomsky-feeds-scalar-circuits-on-familiar.md).
