# Does inherited arrangement regulate a birth?

Owner: Run it. Let's see if the superpatterns can evolve their own way of regulating reproduction at the cellular level to ensure their survival.

Queue 265. Prediction before running at dc16b3c8. Lookup L30, L204,
Oppenheimer and [the fourth neighbour](2306-turing-delivery.md) suggest
testing birth suppression directly. Reuse the fixed torus and the site's
frozen seed 11. The objects under selection are HighLife configurations,
not new brain controllers. No change to the colony, its genome or its reader.

Start with standing variation, all four-slot words of weight two or three.
Place one extra cell in an otherwise vacant site near a stamp at birth.
Use only equal-weight comparisons exposed at the same vacant coordinate.
Expect differential copying, but simple avoidance is a rival. Demand a
shared empty target where the failing pattern has three neighbours and
the successful pattern has four including the same three. Require forcing
that birth to hurt the winner and blocking it to help the loser. Score
exact full daughters at 96 ticks. Screen with the scalar reference, then
replay live. Use the first match as exploratory, not a held-out result.
Check undisturbed matched starts and pass on actual offspring by a fixed
spatial cut, including damage. Selection on variants is distinct from
creating new geometry and from learning during a lifetime.

## Outcome

This is a selected inherited shape in a supplied environment. The
higher-level copy is a four-slot diagonal word. Each one is a 12-cell
replicator. The 80 by 80 torus uses the previous bench. Each generation
runs for 96 ticks. Copy the two 17-square daughter windows at positions
0 and 2 into separate fresh dishes centred at position 1, translating
all cells, including debris. No template repair, ranking or reseeding
by word. The lab supplies the disturbances and passage. The fixed
HighLife dynamics supply the cell births, copying and variation after
the disturbance. No controller was trained. The result is exploratory.

### How the environment was found

* At birth, all 115 vacant sites next to the full stamp layout were
  tried for each of ten words. No matching gate. Across phases 0 to 11,
  1,724 candidate local comparisons with one touching added cell gave
  no protected pair. [Initial](../../playground/highlife/regulation.json)
  and [phase](../../playground/highlife/regulation_phase.json) records.
* Lookup on interference offered no new part. Following the earlier
  fragment result, try two or three cells around a candidate birth.
  Requiring immediate return to the undamaged trajectory after the
  intervention yielded no reciprocal result over 362,610 local candidates.
  Allowing three more ticks found the first match at candidate 101,410.
  These are overlapping tests. [Immediate](../../playground/highlife/regulation_cluster.json)
  and [delayed](../../playground/highlife/regulation_cluster3.json) receipts.
  The challenge and genotype were selected together. This gives no
  estimate of how often protection evolves in an arbitrary world.

### A causal birth test

Coordinates relative to the parent. After four ticks add (14,4), (14,5),
(14,6). At the next update (13,5) has three neighbours for 1101 and
0101. It is born. For 0111 a cell at (12,6) has developed, supplying
a fourth neighbour that prevents this birth. By tick 8 the challenged
0111 rejoins its clean trajectory. At 96 its whole board equals the
two clean copies. The diagnostic toggle changes only (13,5) at tick 5.

| Parent | Exact daughters | Exact after toggling the birth |
| --- | ---: | ---: |
| 1101 | 0 | 2 |
| 0101 | 1 | 2 |
| 0111 | 2 | 0 |
| 1111 | 2 | 2 |

1101 and 0111 have equal mass. A fourth neighbour by itself is insufficient:
1011 also prevents this birth but produces no exact copies. Another
surprise was 1110 giving a 1111 daughter. The latter copies under both
toggles. No credit to this birth for that alternative route.

### Variation and selection

We searched for sources of the already identified 0111 in the 14 other
nonempty four-slot starts. Six of 1,610 single additions yielded it in
a daughter window. An added cell at (16,11) on 0101 produced an exact
0111 at site 0. Without passage the same word appeared at site 1 at 192
amid other material. With passage its isolated offspring inherited the
protective arrangement. Starting with one control 0101 and that actual
0111 daughter gave one and four intact copies after two challenged
generations, four each without exposure. The seed 11 frozen volume
matched the reference measurements on this lineage, including the
toggles. [Live](../../playground/highlife/lineage-live.json) and
[reference](../../playground/highlife/lineage-reference.json) records
use decimal words, zero for empty, minus one for other material.

To test enrichment without selecting the two daughters by hand, start
115 dishes as 0101, add a different single cell to each, then pass both
windows in every dish. Two 0111 and 90 intact 0101 appeared among the
230 initial samples. A single cell alone died. The timed challenge in
an empty dish did not seed either window. All arms below start with
the very same pool and run five further generations. This full sweep
uses scalar HighLife, grouping identical physical states by multiplicity.
It counts 7,360 windows per arm. No counts below are independent seeds.

| Condition | 0101 | 0111 | All intact nonempty words |
| --- | ---: | ---: | ---: |
| Challenge at 4 | 91 | 64 | 219 |
| No challenge | 2912 | 64 | 3648 |
| Challenge at 0 | 91 | 0 | 91 |
| At 4, force site alive at 5 | 91 | 0 | 155 |
| At 4, force site empty at 5 | 2912 | 64 | 3584 |

[Counts](../../playground/highlife/selection.json). At 4 the other 64 intact
copies are 1111. The advantage comes from fewer successful competitors.
The absolute number of 0111 copies is the same without stress. Cells
outside both collecting windows cannot contribute. Changing the exposure
time to zero reverses the advantage. The one-generation timing sweep
found two copies of 0111 at delays 4, 6 and 7 only. This is passive,
phase-dependent suppression through geometry. No evidence of sensing
a need, active feedback control or evolution of the HighLife rule.

### Replay

From the repository root with Node 22 run
`node playground/highlife/check_regulation.cjs` for the population and
receipt checks. Add `--full` to regenerate the searches and live trials
in memory and compare every JSON. See [lineage](../../playground/highlife/lineage.cjs),
[selection](../../playground/highlife/selection.cjs) and
[runner](../../playground/highlife/check_regulation.cjs).
Next test phase variation during selection in place of fixed exposure.
