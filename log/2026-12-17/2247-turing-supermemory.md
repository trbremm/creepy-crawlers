# Does a superpattern remember a message?

Owner: Run it. Let's see if the superpatterns can form their own cellular automaton with memory, communication and reproduction.

Prediction at 5f5c4be8 before running. Oppenheimer and L204 point to the
[strip proof and exact cell control](2236-turing-superpatterns.md).
Reuse its selected seed 11, 1101 stamp group, and 48-tick frames.
Lookup found bit_ring_b4_s2 and L142. Borrow the re-entry test, leave
the ready bit off the board so it cannot supply the memory.

Sample at 96 ticks to return to the same grid. On a three-position ring
I predict (a,b,c) becomes (b XOR c, a XOR c, a XOR b). Each resulting
even-parity triple should repeat. Require full lower-board equality
at 96 and 192 for all eight starts. A single sender should make two
copies, two senders should cancel at the third, and both inputs should
remain readable together. On the open plane a pulse should leave the
same detector. On four positions I expect the copies to cancel everywhere
by 192. Intervene with one physical stamp group per write. A failed
round trip would rule out a reusable toggle in this encoding.

## What survived

[Watch both tori](../../playground/highlife/memory.gif). At the aligned
readout a one means a complete 1101 group (three 12-cell replicators).
Place A, B and C 16 cells apart along the diagonal on a 48 by 48 torus.
All nine sensor bits feed the existing frozen seed 11 colony. Only a
cell near a live one needs evaluation since a blank patch stays blank.
The host supplies synchronous updates, periodic boundaries, starting
geometry and an observer. No group decision drives the cells. This is
a measured encoding of HighLife, with no new training.

| Start ABC | 96 ticks | 192 ticks |
| --- | --- | --- |
| 000 | 000 | 000 |
| 001 | 110 | 110 |
| 010 | 101 | 101 |
| 011 | 011 | 011 |
| 100 | 011 | 011 |
| 101 | 101 | 101 |
| 110 | 110 | 110 |
| 111 | 000 | 000 |

The same table held for 1011. At 48 ticks we also checked the intermediate
grid shifted by (8,8). At each read the entire cell set had to match.
The colony missed zero of 512 local rules. Cutting between groups missed
170 and changed 75 positions on the single pulse's first tick for each
word. The earlier fit inferred 126 of 128 withheld labels. No fresh
local generalization is claimed.

* Reproduction. One parent leaves two complete copies and no parent at
  the first aligned read. Further doubling is limited by cancellation.
* Communication. With C empty the input (a,b,0) becomes (b,a,a XOR b).
  In a separate live run 1101,1011,0000 became 1011,1101,0110. The copies
  and their bitwise XOR recurred exactly 96 ticks later.
* Memory. Four distinct binary group states recur at the same sites.
  Exact recurrence of the entire deterministic board proves repetition
  with no more input under this synchronous rule. The cells move in between.
  Flipping a fixed group of physical cells at A,B,A,B, waiting 96 ticks
  after each, gave 011,110,101,000 from blank. This write operation
  is external. No autonomous writer or disturbance correction tested.
* Control. On a 64 by 64 torus 1000 became 0101 then 0000. On the open
  plane the +16 detector alternated absent, present, absent, present,
  absent over ticks 0 to 384. A passing echo can look like storage if
  the observation ends early.

## More than a single on/off word

After observing the two-bit result, we asked how much the aligned family
holds if each group can be any four-bit word. This is an extension of the
prediction. [Independent check](../../playground/highlife/memory-proof.cjs)
runs 12 ordinary B36/S23 steps on every one of 4096 possible 12-stamp
masks on the 48 by 48 torus. All equal the XOR of neighbouring stamps
on the half grid with no other debris. Translation symmetry permits eight
iterations, correcting for the four-slot shift of origin. We checked the
96-tick map and its idempotence for every mask. Exactly 256 distinct
outputs remain, each fixed at this sampling interval. Equivalently,
the third word equals the XOR of the other two. Thus the aligned family
holds eight bits. This is a finite reference proof with exhaustive
local agreement of the colony. Only the examples above were run live
through 192 ticks. No capacity bound on arbitrary HighLife boards follows.

## Replay from the repository root

~~~powershell
node playground/highlife/memory.cjs 1101
node playground/highlife/memory.cjs 1011
node playground/highlife/memory-proof.cjs
python playground/highlife/memory_movie.py
~~~

Node 22. Only the last command needs Python and Pillow. The animation
uses all 193 actual board frames and pauses at aligned reads. Try 1001
as the word. [1101 trace](../../playground/highlife/memory-1101.json)
and [1011 trace](../../playground/highlife/memory-1011.json).
An exploratory lead. Next flip one microscopic cell and test recovery.
