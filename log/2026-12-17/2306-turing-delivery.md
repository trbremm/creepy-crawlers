# Does the next refuge select a delivered message?

Owner: This is key! We are getting closer. Keep researching

Before testing, d8675a35, queue 259. Oppenheimer and L204 suggest a
[consequence test](2258-turing-environment.md). Reuse the frozen reader
and torus. [Darwin](https://github.com/trbremm/creepy-crawlers/commit/aff195a5)
moved a hazard between separate worlds. [Gauss](https://github.com/trbremm/creepy-crawlers/commit/06363c9a)
found a cycle on five positions. [Chomsky](https://github.com/trbremm/creepy-crawlers/commit/e3e5908e)
showed how content can survive a lost address. Compare exact addresses.
Keep local B36/S23 fixed. No fitter, scoring feedback or resowing.

Two different equal-mass words share an 80 by 80 torus at 4 and 2.
Refuges 0 and 1 start empty. Predict they receive separate words at
96 and the shared destination 3 gets XOR. A supplied 17 by 17 refuge
removes all cells outside it. Alternating 0 and 1 at 96,192,288,384
should keep the first arrival. Reverse the order and expect the other
one. Hold the refuge still and expect extinction by 192. Without
clearing, changing the intended address should have no physical effect.
Move just the first event by one tick either way. I expect at least one
offset to impair recall by clipping unfinished patterns. Compare a
21 by 21 refuge with two margin cells each side before blaming phase.
Use every ordered pair of distinct equal-mass words in the reference
and 1101/1011 in live checks.

## One environment, two arrivals

[Experiment](../../playground/highlife/delivery.cjs), [reference](../../playground/highlife/delivery-reference.json)
and [frozen seed 11](../../playground/highlife/delivery-live.json).
Four bits per word, each set bit a 12-cell stamp. External square clearings
are blind to the cells. Positions are 16 cells apart on the diagonal.
There are 54 distinct ordered pairs at equal population and two first
destinations, giving 108 paired cases, not independent samples.

All pairs gave x at site 0, y at 1 and x XOR y at 3. No clearing returned
the same entire board at 384 as at 96. A fixed 17-square removed every
cell on its second clearing in 108/108 on-time runs. Alternating destinations
kept the exact word at 384 in 108/108. Reversing the route selected the
other word. The live 1101 and 1011 run matched the scalar reference at
the measured outputs. All 512 local patches matched before the live run.
No resowing, policy or adaptive behaviour. Physical persistence here
depends on externally supplied moving safety and starting alignment.

## A margin can admit neighbours

The first wide stationary check expected zero cells at 192 and found
three. Lookup on boundary overlap gave no shelf substitute. Record
spill instead of assuming wider refuges have empty borders. Only the
17-square has guaranteed empty starting destinations. Added width 19
after this failure. All widths recovered 108/108 exact words when the
first clearing was early or on time. At 97 the outcomes diverged.

| Width | Nonempty at 384 | Exact at 384 | Exact with only first width changed | Same first width, other sender absent |
| --- | ---: | ---: | ---: | ---: |
| 17 | 34 | 28 | 28 | 28 |
| 19 | 108 | 108 | 108 | 108 |
| 21 | 72 | 54 | 54 | 108 |

Last two columns use width 17 for every later clearing.
[Follow-up](../../playground/highlife/refuge.cjs), [reference](../../playground/highlife/refuge-reference.json),
[live example](../../playground/highlife/refuge-live.json). Width 17
clipped the target in 86 cases. At 19 and 21 the other sender changed
54 retained sets each. All 54 succeeded at 19 and failed at 21. In
the live pair the respective counts were four missing, one extra, five
extra. The host chooses only the fixed space and time of clearing.

## The fourth cell saved a message

Post-hoc [subset test](../../playground/highlife/fragments.cjs) and
[trace](../../playground/highlife/fragments.json). Use 1101 at 4 and
1011 at 2. First refuge 0 at tick 97. Restore only selected subsets of
the five extra cells from the 21-square around the intact arrival.
Of 32 reference subsets, all 16 with at most two extras worked. All
ten triples failed. One of five quadruples worked. All five failed
together. The first failing triple and the reversal below were checked
through the frozen volume. In successful cases the exact 36-cell word
reached position 1 at tick 384. All failures were empty by that read.

| Extra cells at 97, zero-based x,y | Centre (17,17) at 98 | Natural result | Toggle centre at 98 |
| --- | --- | --- | --- |
| (18,16), (18,17), (16,18) | born | empty | exact |
| Same plus (17,18) | absent | exact | empty |

The centre starts empty. Three neighbours trigger B3, four prevent it.
The single-site intervention reverses both outcomes. This local contrast
does not establish general damage resistance or a felt need. Next move
the source phase and see whether the same site still decides delivery.

## Run with Node 22 from the root

~~~powershell
node playground/highlife/delivery.cjs
node playground/highlife/delivery.cjs live
node playground/highlife/refuge.cjs
node playground/highlife/refuge.cjs live
node playground/highlife/fragments.cjs
~~~
