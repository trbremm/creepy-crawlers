# Can HighLife copy a pattern of patterns?

Owner: If we can reproduce high life well now, what if we go one layer above and try to go super patterns

Exploration at f1990e4f. Lookup L204 and Oppenheimer point to the
[swap reader](2113-can-highlife-infer-which-sensors-can-trade.md).
Reuse the selected seed 11, check all 512 patches and interrupt its links.
No new training or unseen local labels. An initial scalar look at the
12-cell replicator showed two copies at 12 and two at 24 with a hole.
Prediction before group test: at diagonal spacing four, exactly one parent
produces a copy at the midpoint after 12 ticks. Two cancel. If closed,
an asymmetric 1101 group should copy intact after 48 steps, with no debris.
Check the full cell set every 12 steps. Test all causal windows and move a
single member one cell off the line. An extra pixel refutes exact closure.

## One level, then another

Run `node playground/highlife/super.cjs 1101` from the root with Node 22.
Try 1011 or any nonempty binary word up to four digits containing a one.
[Code](../../playground/highlife/super.cjs) and [default trace](../../playground/highlife/super.json).
A 1 places the 12-cell stamp below. Each slot advances four cells right
and four down. Zero leaves the slot empty. All stamps start in phase.

~~~
..###
.#..#
#...#
#..#.
###..
~~~

A board containing just 1101 changed as follows. A dot is an empty slot.
These are decoded snapshots on the diagonal, with no other live cells.

~~~
  0  ........##.#........
 48  ......##.###.#......
 96  ....##.#....##.#....
144  ..##.###.###.###.#..
192  ##.#............##.#
~~~

Each 48 ticks, isolated groups send a copy eight cells each way along
both axes. Simultaneous arrivals cancel. At 96 the centre is empty.
At 144 four copies coexist. The full sets matched every 12 steps through
192, also for the mirrored word 1011. Replacing each 1 of 1101 with 1101
and the 0 with 0000 gave 1101 1101 0000 1101. The 108 live cells became
two exact copies after 192 ticks, shifted by (-32,-32) and (32,32).
The mirrored construction also passed. No resets, cleanup or copying
between observations. These aligned starts were supplied by hand.

## Why these tests cover more than two words

The lower engine re-evaluates the site's selected frozen colony at every
candidate cell, each tick. The all-blank input stays blank. Node matched
the independent B36/S23 function for all 512 patches. The scalar function
alone checks the following finite proof. No prediction feeds the colony.

After 12 ticks, every output in the vertical strip x=2..5 can depend only
on input columns -10..17, since a radius-one update moves information
at most one cell per tick. Stamps span 4i..4i+4, leaving i=-3..4. For
all 256 masks we checked the entire strip, including absence of debris.
Zero mismatches against the following rule. Each stamp sends a child
two cells along each diagonal direction on its axis. Keep odd arrivals
only. By translating the strip by (4,4) we cover the plane. The new
layout is the same lattice translated by (2,2), so the argument iterates.

Thus on this family a step on stamp occupancy is the XOR of two shifts.
Squaring cancels the two middle terms. Repeated squaring gives shifts of
plus and minus 2m cells on each axis after 12m ticks for m a power of two.
Any isolated word fitting m slots therefore reappears twice, intact.
This is a property of the specified automaton and encoding. The finite
Node runs test the physical implementation at small coordinates. No claim
of arbitrary layouts, novelty of the mathematics or learned hierarchy.

## Break it

The aligned pair gave 24 predicted cells at 12 ticks. Moving only the
second stamp one cell right gave 40 cells, 42 positions different from
the aligned prediction. Cutting between groups cost 170/512 local answers
and 49 first-tick positions on the aligned pair. This is a fixed-reader
exploration. The [earlier fit](2113-can-highlife-infer-which-sensors-can-trade.md)
inferred 126 of 128 held-out labels. We tested composition and used no new
local training. Next try a phase slip and look for a return to alignment.
