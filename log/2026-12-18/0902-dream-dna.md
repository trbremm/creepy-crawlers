# Dream DNA for an individual Dreamscape brain

Owner goal: Let's create a dream dna. Use pandora's full capabilities to improve the local Dreamscape tool to design relevant dreams for a specific brain by itself.

Base 86e727b0. Growth brief had no dream case. Lookup L117 suggests testing
practice against copying and following through to live motion. Oppenheimer
and the Aurora school point to a smaller question. Can the local planner
vary a lesson for this individual and measure whether that variation reached
it? Reuse the recursive hive planner, school offsets, Yang matched futures,
Mendel boards, Dreamscape audits and cold workers. Prior rotation depends
on room index alone. The older school only runs Aurora. A grip bit could
yield zero slip. Keep the existing schedules intact.

Prediction before trials. With equal starts, the planner can produce a
different recipe as memory or the brain changes. Require exact replay
after restart. Compare selected and fixed lessons on an unused offset and
seed. A tie or reversal there limits transfer. Scores stay in the lab.
The designer supplies bounded world variation. It cannot change a creature
genome or choose a movement. No live hardware, models or active writes.

## Initial single-screen selector

One 60-tick screen selected the highest scoring exposed fork. The first
attempt to discard physical pose failed on a missing sample. Corrected
the lesson boundary so it needs only tissue and clock. After the fix,
seed 5121 using python -m pandora dream NAME FRESH, two rounds each for
Yang and Lumen, one each for Aster, Aurora and Yin. Fresh test compares
against full mask 7. Lower forecast RMS or more cells is preferable.

| specimen | selected | full to selected |
|---|---|---|
| Yang 1 | nursery | .073229 to .064659 |
| Yang 2 | nursery | .080658 to .092757 |
| Aster | variation | .072195 to .060294 |
| Lumen 1 | nursery | 10 to 5 cells |
| Lumen 2 | variation | 8 to 5 cells |
| Aurora | variation | 11 to 9 cells |
| Yin | nursery | 10 to 5 cells |

Yang and Lumen round two cold replay matched every measurement and end
state. Fixed Yang matched the full arm. Starting again at seed 5121
from that fixed Yang via --from FOLDER/latest.json changed the generated
lesson's slip count from 2100 to 691 and lost .059622 to .075813.
A single screen is unsafe evidence for replacement. In particular the
standard could be excluded for missing slip even if motion transferred
better. Keep it as fallback. Next require confirmation on another offset,
with fresh final tests kept out of selection. Check different seeds.

## Two-screen decision

The original selector is preserved at a8ae84c2. The replacement requires
a strict win against mask 7 on two shifted futures before carrying an
alternative. Rank successful alternatives by screen A. Both conditions
must beat the same reference even if it missed a factor. Only a proposed
replacement has to demonstrate every requested exposure. If the standard
wins, its fresh comparison against itself is uninformative. The post-choice
test has a new shift and seed. It cannot change the selected tissue.
See the [procedure](../../pandora/DREAMSCAPE.md) and
[aggregate](../../pandora/dream_dna_results.json).

The hive sees training summaries, never a motor port or exam. Its existing
question supplies a candidate subset. Python supplies the translation
formula, corner threshold and acceptance rule. I used Codex to implement
the designer and select the criteria. No model or online service designs
the individual runs. The volume senses and moves and runs its existing
memory mechanism, with rest invoked at room boundaries where supported.
The schedule is an external instrument. A lesson is a simulated experience,
not evidence that the volume chose to dream. The genome is unchanged.

At seed 6141 the standard had zero slip for all five fresh boards.
Yang chose the variation (1345 slipping substeps), lowering fresh packet
RMS from .108808 to .103190. Aster chose the variation too (.111886 to
.104512). Yin visited four versus three cells, with 23 versus 33 stalls.
Lumen chose nursery, four cells each with three versus five stalls. Aurora
kept full, as did Yang in its second room. Same-packet RMS uses the full
lesson's live trajectory. Free trajectories can include passive drift.
The fresh shift is in the same family. The different seeds and tests across
versions preclude attributing the difference in win rates to confirmation.

One particularly informative pair uses the same lumen_peer board and seed.
Newborn chose nursery. A copy after the earlier two shared rooms generated
mask 3 instead of 6 and kept full. Screen A tied for nursery, so screen B
alone could not replace it. The comparison includes age. To hold time
fixed, start two Yang copies at tick 180 with different practice histories
and reset the body, seed and recipe parent. Full versus selected histories
yielded 416 versus 1698 slip substeps on generated variations with different
translations. Both retained full. Thus history changed the proposal and
did not always change the decision. No evidence yet of a lasting benefit
or a best schedule. Next compare against a fixed sequence yoked to another
individual across new seeds.

### Rerun

From the checkout use python -m pandora dream NAME FRESH --seed 6141.
Each case gets an empty destination. In the aggregate y is Yang with
--rounds 2. Run aster, yin, lumen (l), aurora (a) and lumen_peer (naive)
once each. Peer adds --from pointing to latest.json from the original
two-round --together run, default seed 171217 (source ffcd1b51). For yf
add --fixed to Yang. For yr and fork use --from pointing to yf and a
single selected Yang lesson respectively, retaining the seed. One timed
run with --hours 0.0005 finished one room here. For reproducibility use
--rounds 1. Screen arrays are full, nursery and variation. Fresh arrays
compare full to selected. Entries are RMS or [cells, stalls]. The raw
working folders, histories, tapes and checkpoints stay local.

Cold --verify matched the complete last state and observations for Yang
after two rooms, the copied peer and the fork. The intervention test
also matched screen packets between the fixed and selected trials and
changed the carried state. Run python -m unittest pandora.test_dream_dna
pandora.test_dreamscape_yang pandora.test_dreamscape (7 tests), python
-B -S -m pandora growth check (12 tests), and node --test with the four
pandora/test_dreamscape_{health,terrain,together}.mjs and test_hive_school.mjs
files plus volumes/test_dreamscape_sleep.mjs (19 tests). All passed.
