# What survives the clock?

#315 at 0f22708f with Turing d2624485. Owner asks "Next frontier.
Work with Turing to make the temporary seams themselves carry meaning
and memory independently of timing." Turing's independent prediction:
distributed sensing may help but favor the latest edit. Test selective
transfer of an earlier answer between fully correct histories with
identical endings, unchanged newest answers and randomized delays.
No private inputs. Reuse his interrupted Voice probe, #311 distributed
receptors and the #305 forward context table. Lookup L191 and the brief
suggest testing different state codes, time and the hidden index.

Before running. Turing got 22/96 complete and zero correctly recovered
matched pairs using three-level contacts with a supplied search.
Use a complementary pair of axial contacts per surface position, signed
strain and heterogeneous response rates. Give the 27 pairs the same
total conductance budget, use 255 levels per contact including neutral,
and never leave wave state between stimuli or identical requests. No
event counter. Supply a latch in silence. Fit only the existing dense
motor links from practice. Compare one shared rate, three levels,
rotating addresses, neutral contacts, fixed contacts during reading and
the original 48/16 partitions. Report all three development founders,
then 101,103,107 separately. Expect better two-edit recall but trouble
at three. A match with rotation or a failed cold graft would defeat
the interpretation. This is a wider, higher precision representation,
not an equal-cost improvement on Turing's original learner.

Count complete histories, unchanged targets, all different-answer
matched endings and stricter pairs. Vary silent gaps before, within and
after observations and between identical reads. Graft both ways using
only contact strengths into a restarted process. Test which memory
component changes if only a spatial subset moves. Lasting memory
during idle is supplied. The question is whether usable content can
ride those contacts without relying on elapsed time.

Before replication. Varied 48/48 in the first three original splits.
Uniform 7/48, ternary 6/48. Original strict pairs contain no two
histories with the same starting facts and ONLY a different earlier
target. Add a separate refit excluding 8 pairs per founder where
the first edit writes the existing value on opposite sides, followed
by exactly the same second edit. Each initial state gets two distinct
second edits. Swap only the contacts receiving the side bit or only
the two factual banks. Require the newest answer to remain correct,
and earlier target to move only with the side bank. Also test reseating
a factual bank on original strict pairs. The partitions overlap across
schools. Keep their results separate. Vary gaps independently 0 to 31
and train with no gaps. No tuning on 101,103,107.

Before grafts. The initial quick screen reused the old raw starting
pair. Its low bit shares the later event channel and would contaminate
a side-only intervention. Use #311's consistent coding for all formal
runs (initial symbol 2*pair). This is an input alignment change, with
no earlier answers supplied. Retain the quick screen numbers above.

Follow-up declared after the first three formal founders. Founder 29
recovered all targets but only 27/32 pairs. Original partitions 44/48
whole. The no-op trials got 48/48 directed side transfers, zero target
changes on fact transfers. Investigate coverage of response rates. Use
a supplied grid of retention rates .1, .5, .9 on both excitation and
read, all nine combinations per receptor bit. Compare 255 levels with
31 levels. Same 27 pairs, no change to motor budget. Check both schools
and keep earlier random-rate results separate. Exploratory because this
uses the same binary cases.

The first grid run halted on the conductance check. Complementary
fractions rounded to different sides of a half-level when multiplied
by .5. Reconstruct the signed integer before updating each contact.
Keep the examiner's invariant. Repeat the original arms. The corrected
grid got 96/96. Before a final boundary test, expect deterioration
when the same grid is asked about a third edit. Test all 256 histories
per founder and separately replay a long silence on two edits.

## Findings

Source lineage includes Turing 7a18d9cd and d2624485
(log/2026-12-18/1253-turing-learn.md on his branch). Adapted the
interrupted contact probe from his diff against 7f059a3f. His 22/96
used three founders and repeated gaps. Our denominator is six
founders (11,29,47,101,103,107) times 16 withheld cases each from
one 64-case universe. Capacity, coding and evaluation changed.
Compare within our arms. Early exploration guided choice of grid.

The Mendel prescription pairs 54 axial contacts in 27 opposing pairs
in a 3^4 Voice field. Each pair sums to one. Each input bit drives
nine sites with seeded orientations. A local strain writes a quantized
mixture of the previous signed strength and the new strain. A common
probe excites the wave and attenuates the trace. Silence latches it.
All displacement and velocity are cleared between events. Only motor
projections were fitted on 48 examples. Cold reads in a separate process
receive strengths and pauses with the same pupil. No hive or model calls.

Complete two-edit histories out of 96 with 255 levels reached 13 at
identical retention, 88 at random rates and 96 with the grid. Three
levels with random rates gave 18. Grid with 31 levels gave 93.
Grid with neutral contacts gave 5, rotating intact pairs by one location
gave 4 and freezing the contacts during read gave 0. Random gaps 0-31,
a restart on the first case per founder with a 53-step wait and gaps of
127 and 257 retained both answers for the grid.

All 78 matched ending pairs were jointly correct. In 30 pairs sharing
the latest edit and answer, both directed whole grafts moved the older
answer while retaining the latest (60/60). A separate refit reserved
eight pairs per founder differing only in the first no-op target.
Transplanting the target bank switched that target 96/96 times,
transplanting the facts switched it 0/96. These are paired interventions,
not independent samples. The spatial separation is supplied.

A third edit broke complete recall (428/1536 exhaustive histories across
founders, facts 3023/4608 and side 4000/4608). This is a fixed input
comparison. Event boundaries, the latch, input roles, probe and rate
diversity are engineered. Timing here means inserted silence only.
Next vary edit depth during training and withhold four edits. Check for
contact collisions before enlarging the reader. No autonomous discovery
of roles or general creature memory is established.

[Commands and checkpoints](../../ouroboros/contact-memory/README.md).
Codex-assisted coordination, implementation and Turing advice. Turn
count unknown. Local execution. The metric pass covers the experiment,
including the failed depth challenge.

## Follow-up on the extra edit

An exact collision at the end of writing would force some errors even
with an ideal decoder. Each founder produced 256 different strength
vectors for all 256 three-edit histories before the first read.
This rules out exact collisions there. It leaves separability, noise
sensitivity and loss during subsequent probes open. Count distinct
required remaining answers per trace after each probe before spending
more contacts. Run from the repository root with Python.

```python
from pandora.contact_lab import LAB, SEEDS, cases, codes
import json
rows = [dict(r, observations=[2*r["start"], *r["observations"][1:]]) for r in cases(3)]
for s in SEEDS:
    gene = json.loads((LAB/f"{s}-grid-pupil.json").read_bytes())["gene"]
    loads = codes(gene, rows, s+10000)
    print(s, len(rows), len(set(map(tuple, loads))))
```
