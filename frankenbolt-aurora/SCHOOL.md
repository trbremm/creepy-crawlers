# How Aurora's school asks a smaller question

Aurora rolls, remembers and sleeps in Dreamscape. Between lessons the
[planner](../pandora/hive_school.mjs) receives only the completed room's
conditions, distinct cells and stall ticks. It uses the new hive's
[investigate](../docs/recursive-hive/core.js) operation from 0153bc94.
The planner runs separately from the live volume and never selects a roll.
The [original genome](genome.json) stays fixed. No shared training memory,
language model, hardware or peer is involved at runtime.

## Try changing one observation

From the repository root in PowerShell, try seven visited cells and then
eight. The first observed room is the nursery. The second has all three
challenges. Only the second coverage count changes.

~~~powershell
foreach ($places in 7,8) {
  $rows = @(@{mask=0;places=12;stalls=0},@{mask=7;places=$places;stalls=2})
  ConvertTo-Json -Compress -InputObject $rows | node pandora/hive_school.mjs
}
~~~

The hive first asks for room 6, then room 1 in the alternate history.
Room codes add **1 for relief**, **2 for patchy grip** and **4 for
a moving light**. Zero means level ground, uniform grip and steady light.
A room is weak below eight cells or above twelve powered stalls. These
are screening thresholds we chose. The animal receives no score.

1. Begin in the nursery and try the full problem. Each class lasts 18
   simulated seconds. Physical pose, velocity, spin and delivered roll
   reset. The internal map, estimated position, trail and clock continue.
   External scheduling calls lifetime replay after each class.
2. Consider nine hypotheses. One combination is sufficient to cause
   difficulty whenever present, or every room is difficult, or none is.
   Starting with the full problem, remove one condition at a time and
   descend through weak combinations. Ask the first untried question
   where surviving hypotheses disagree. If none separates them, use an
   untried room for coverage. Preserve contradictions. Finish with a revisit.
3. Challenge that explanation by returning to the same nursery checkpoint
   for all eight combinations. These disposable branches cost eight extra
   episodes per seed. They never train the pupil. The second planner can
   abstain if the explanation is unresolved, incompatible or trivial.
4. Recursively simplify around the isolated difficulty. Reverse the path
   to build up from nursery to full challenge. Compare two final practice
   rooms starting in a corner against the same lessons starting centrally.

This is a finite language of teaching conditions. We supplied the factors,
hypotheses, order of ties, budgets and decision to include corner practice.
The hive chose questions and assembled schedules. It cannot invent a new
sense or decide what the creature should want.

## Reproduce

Use a fresh folder and the lab Python and Node environment. The first
command runs both six-room childhoods and the first transfer tests.
The next three commands use disposable copies of local checkpoints. The last
checks the recorded measurements, decision traces and hashes. Do not commit
the local folder.

~~~powershell
node --test pandora/test_hive_school.mjs
python -m pandora.hive_school spawn/local/school
python -m pandora.hive_school_forks spawn/local/school
python -m pandora.hive_school_rebuild spawn/local/school
python -m pandora.hive_school_exposure spawn/local/school
python -m pandora.hive_school_report spawn/local/school
~~~

See [the predictions](../log/2026-12-18/0758-hive-school.md) and
[measurements](school.json). Every transfer starts with a separate copy.
Use the same motor seed and light phase per pupil. Unseen rooms shift
the relief and grip patterns together. The test changes their alignment,
not the underlying wave functions. A powered stall is under 0.4 mm
of travel while commanded to roll. Count distinct 16 mm cells over 180
ticks. A lower-left corner escape requires 1 cm clearance beyond the shell
from both walls within 60 ticks. The motor-off copy measures passive drift.

## Which childhood helped?

| First unseen offsets, six trials | Cells | Stall ticks | Escapes |
| --- | ---: | ---: | ---: |
| Hive | 68 | 45 | 2 |
| Fixed | 60 | 53 | 3 |
| Newborn | 57 | 40 | 3 |
| Passive | 18 | 0 | 0 |

All three hive pupils followed 0,7,6,5,1,7. The fixed school used
0,1,2,3,7,7. Both have 1,080 ticks and six rests. The hive arm covered
more ground and escaped less. The experiment cannot separate adaptation
from the lesson order. In the familiar room the hive covered 26 cells,
fixed 21 and newborn 19. None cleared the familiar corner.

For seed 5121, the rolling diagnosis implicated relief alone. A copy
after nursery covered nine cells with relief alone and four with relief
plus moving light. The other seeds implicated relief alone in both checks.
These are distinctions inside a small supplied model. The two diagnoses
both compiled to 0,1,5,7,7,7. They did not give distinct practice schedules.

| Second unseen offsets, six trials | Cells | Stall ticks | Escapes |
| --- | ---: | ---: | ---: |
| Rebuilt with corner practice | 56 | 35 | 3 |
| Rebuilt with centre practice | 47 | 31 | 3 |
| Original hive | 61 | 42 | 3 |
| Newborn | 49 | 47 | 3 |
| Passive | 15 | 0 | 1 |

Every powered animal escaped on one offset and failed on the other.
Practice did not raise escape counts. The two offset sets have different
difficulty. Compare rows within a table only.

The exposure check replays the nursery fork and moves only the grip
pattern if the full room caused zero slipping. It reports actual slipping
substeps out of 3,600. This measures delivery of an experience. Whether
the creature learned from it requires another comparison.

[Moving grip alone](exposure.json) produced 434, 593 and 443 slipping substeps in the three rooms that originally delivered none.
