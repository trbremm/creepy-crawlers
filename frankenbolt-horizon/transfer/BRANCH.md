# Who gets the sixth test?

Reserving a structural edit for the original founder hurt prediction in
11 of 12 new motion worlds. On memory it lowered the average slightly,
but the incomplete cues that inspired the rule got worse. Keep uniform
sampling as the reference. The proposed reservation fails the
[predeclared test](BRANCH-PREDICTION.md).

| Mean error in m/s², lower wins | Motion | Memory |
|---|---:|---:|
| Unchanged founder | .021707 | .026769 |
| Shared first five | .015014 | .019278 |
| Sixth structure on material winner | .012381 | .018875 |
| Sixth structure on founder | .012955 | .018732 |
| Founder and five uniform alternatives | .010769 | .018065 |

The sixth test helped on average in both placements compared with stopping
at five. The question is where that test buys more. In the first motion
comparison on 9101 the material winner retained all its deformation.
Adding the first angular harmonic on fixed axes there won the slot and
averaged .01918 across the exam. Offering it on the .985 retention founder
instead left the constant correction on the material winner in first
place at .02055. Both searches had access to the unchanged founder.

| Reserved against staged | Wins | Ties | Losses |
|---|---:|---:|---:|
| Motion proposals averaged over exams | 108 | 1992 | 1500 |
| Motion worlds averaged over proposals | 1 | 0 | 11 |
| Memory proposals averaged over exams | 24 | 21 | 27 |
| Memory lives averaged over proposals | 6 | 0 | 6 |

Motion error rose on ordinary ground (.00697 to .00768) and limited
traction (.01779 to .01823). Complete memory error fell from .01517 to
.01451 while missing-cue error rose from .02258 to .02295. The much
stronger single recipe from [Horizon II](README.md) remains useful. Finding
it once does not make a blanket search rule useful.

## What was measured

Use [Hive 2.0](../DESIGNERS.md) grids and its equal-weight error judge
throughout. This changes the earlier Horizon II source-count objective.
It tests a proposal rule on isolated volumetric measurements. There is
no claim about live driving. Mendel determines which candidate can be
offered. The material acquires its own residuals or paired deformations.
Pandora compares saved measurements between trials. No table supplies an
action. No breeding or changes to the existing designers.

On each design world the [proposal code](../../mendel/horizon_branch.py)
enumerates every three-material subset and ordered pair of different
structures. The first structure goes to the best material including the
founder. Only the recipient of the second changes. [Pandora](../../pandora/horizon_branch.py)
selects the lowest design loss among all six, breaking ties in grid order.
The uniform comparison counts subsets by their best ranked member.
For a nonfounder winner choose four worse alternatives, while for a
founder win choose five. Direct enumeration agreed for the first design
world of both grids, 749,398 and 11,628 subsets respectively.

Choices use only the archived design tables. Exam generation ran separately
while the choices were prepared. [Motion](branch-motion.json) uses 9701–9712,
new seeds with familiar angle geometry. [Memory](branch-memory.json)
uses familiar fine histories 613–624 from this folder, with five separate
single-sample omissions. Its RMSE combines both faces before averaging
over omissions. The four previously scored recipes matched their saved
errors on every life. Grid values are normalized by .03 m/s².
[Choices](branch-choices.json) and [results by world](branch-results.json)
retain the full comparison. Repeated proposals on shared worlds are
dependent. The five-test prefix is a post hoc budget diagnostic.

## Replay from the repository root

    $env:OPENBLAS_NUM_THREADS=1
    python -m pandora.horizon_branch --freeze --verify
    python -m pandora.horizon_branch_tables motion --verify
    python -m pandora.horizon_branch_tables memory --verify
    python -m pandora.horizon_branch --verify

The first and last commands alone check choices and results against the
saved tables. The middle two regenerate the underlying measurements.
