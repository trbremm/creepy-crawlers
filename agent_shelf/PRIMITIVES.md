# Does a missing operation leave a geometric trace?

Two creatures react to three successive binary cues. The first says yes
only to **000 or 110**. The second says yes only to **000 or 111**.
On each cube, flipping a single cue changes the answer along six edges.
The first creature needs an equality test under our rules. The second
needs more memory even if it can use every possible two-input operation.

![Two equally sensitive cubes and the tetrahedra of parity](information/frontier.svg)

The figure is drawn from the truth tables. The geometry lives in the space
of possible inputs. We have not observed tetrahedra of neurons in a brain.

## Try changing one corner

From the repository root run

~~~text
python -c "from agent_shelf.information.frontier import diagnose; print(diagnose(65,3))"
~~~

Bit number x of the integer gives the answer in world x. Try 129 for
opposite corners and 150 for odd parity. The diagnostic only uses future
answers and square faces. It returns a feasible input order and minimum
number of XOR-family calls, or reports how many distinct histories must
be retained in the best order. The order uses zero-based coordinates.
Small complete tables only. This is a structural prediction. Check
affordability separately.

## What counts as new?

The [earlier growth study](GROWTH.md) found that storage could match a new
relay. Here the reader retains exactly one persistent bit. It loads the
first input and then updates in place from the state and the next bit.
Each position can have its own fixed gate. The final state is the answer
up to a fixed choice of polarity. There is no auxiliary decoder, saved
copy, free buffer, feedback from outputs or access to future inputs.

The existing library contains all signed two-input threshold gates,
including constants and projections. Enumerating all sixteen binary
operations adds just XOR and its complement XNOR. They act as a conditional
reversal of the stored bit. We count either polarity as one use of the
same primitive. A model that already has equality can already do this.

A new operation here means a capability missing from this machine under
the declared constraints. The search did not train neurons or demonstrate
spontaneous invention. We allowed input permutations as alternative
presentations decided before sensing. If changing arrival order would
require physical storage, use the fixed order numbers instead.

## How to read the geometry

**First check memory.** For each prefix write the answers it would give to
every possible continuation. Equal rows can share a state. Different rows
must remain distinct because the same continuation will demand different
answers. Three rows at one cut rule out one bit. Conversely if all cuts
have at most two rows, encode their identities with one bit. Appending a
bit takes equal rows to equal rows, so a two-input table always suffices.
Try another available order before ruling out the task.

For the opposite corners, after two cues the possible rows are 10 for 00,
01 for 11, and 00 for either mixed history. Symmetry defeats every order.
For the face diagonal the answer is equality of the first two cues AND
a zero last cue. The equality result fits in one bit.

**Then look for checkerboards.** Fix all but two inputs. Draw a link
between those axes if any such square alternates yes and no around its rim.
Call this the checkerboard graph. Ignore how many times a link occurs.
For a feasible order, mark the later endpoint of each link. The number
of distinct marks is the minimum number of XOR-family updates. Equivalently,
it is the size of a minimum vertex cover of this graph.

### Why the count is exact

Restrict attention to essential inputs, those capable of changing the
answer. A discarded prefix before the first essential input costs no XOR.
An ignored input can pass the state unchanged. After the first essential
input, each essential update must depend on both arguments. Otherwise the
new cue or all preceding cues would be irrelevant.

A threshold gate has a fixed direction of dependence on each input.
For any fixed older history except one coordinate, its two state values
are either identical or the two possible bits. Neither case can create a
checkerboard with the arriving bit. The arriving axis adds an isolated
vertex among the axes seen so far.

An XOR-family update reverses how the old state is read when the new bit
flips. For every essential earlier coordinate, some adjacent prefixes
differ in state. That edge and its flipped copy form a checkerboard.
The new vertex connects to **every** earlier essential vertex. A later
update that still depends on the state has some input setting that passes
or inverts it. Fix the suffix to such settings to preserve each witness.
A fixed suffix cannot introduce a missing checkerboard on prior axes.

Thus the marked vertices cover all links. Together with the first essential
axis they form a clique, which forces at least that many vertices in any
cover. Removing redundant updates gives the matching upper bound. This
also explains why all feasible orders have the same minimum XOR count.
In three-bit parity all six faces alternate, the three axes form a triangle,
and two updates suffice. In the cube itself the four vertices of each answer
form a regular tetrahedron. Each tetrahedral edge is a face diagonal.

## Exhaustive check against the actual programs

We enumerated 16 squared and 16 cubed gate sequences for fixed orders,
then considered all 6 or 24 permutations. Each nonconstant question and
its inverse count once. Counts in a row are mutually exclusive.

| Bits and available order | Existing gates suffice | Require XOR family | More than two future rows |
|---|---:|---:|---:|
| 3, fixed | 31 | 12 | 84 |
| 3, any | 47 | 28 | 52 |
| 4, fixed | 156 | 103 | 32,508 |
| 4, any | 524 | 659 | 31,584 |

On four bits reordering rescued 924 tasks, 368 using only old operations.
Of the 659 tasks requiring the new family, 566 needed one use, 92 needed
two and one needed three. **Checkerboards alone gave 28,188 false positives**
among 32,767 tasks. A single high-sensitivity cutoff tuned in hindsight
made at least 658 errors. With eight sensitive edges alone there were
124 existing, 48 new and 40 memory-limited tasks.

Width and the marked endpoints made zero classification or call-count
errors. An independent dynamic program retained the cheapest program
for each reachable intermediate table. For all 1,555 five-bit and 9,331
six-bit feasible fixed-order tasks, brute-force minimum vertex cover and
the marked count agreed with that program cost. These larger sweeps cover
reachable tasks only. They are exact finite checks within this model.

## Can the reader afford it?

In the first sweep each update occupies one slot. In a separate stress
test charge one unit to load, one per ordinary update, and one per state
flip starting from zero, including load. Substitute the listed price for
an XOR or XNOR update. Count the worst word, minimizing across programs,
available presentations and final polarity. This is an explicit energy
proxy. It excludes sensor cost, scheduling, physical wiring and offline
search. No joules were measured.

| Four-bit cap | Existing tasks | Additional tasks at price 1 | At price 2 | At price 3 |
|---|---:|---:|---:|---:|
| 7 | 524 | 652 | 310 | 0 |
| 8 | 524 | 659 | 566 | 310 |

A structural need can be unaffordable. Giving threshold gates arbitrarily
many steps to reread the current input still leaves just 14 reachable
two-input tables with one in-place bit. We checked closure to a fixed
point. With **one extra scratch bit** and three gates, save state OR input,
overwrite state with NAND of state and input, then AND those two results.
That synthesizes XOR. This control breaks the original memory limit and
shows exactly what made the operation new.

## What touched the volumetric brain?

The frozen density-one relay_avg_s3 head delivered a sign with one tick
of lag. Every program received the same sign stream. The reader used
handwritten gate tables, and the original board was reset between pulse
sequences. Remove the digital reader and no XOR has been demonstrated.
The one-bit budget applies to that reader alone.

Scout seed 36 was separate. With fresh seeds 361, 362 and 363, eight repeats
of eight words in each of two amplitude ranges, the head transmitted all
384 three-bit sequences correctly. All 43 fixed-order feasible tasks then
passed, including parity. The tested magnitudes were .45 to .85 and .15
to .45. This tests a single trained front end, without a moving body.

## Replay

~~~text
python -m agent_shelf.information.frontier
python -m agent_shelf.information.frontier_cost
python -m agent_shelf.information.frontier_replay
python -m unittest agent_shelf.information.test_frontier
~~~

[Cube counts](information/frontier.json) · [Costs](information/frontier_cost.json)
· [Relay trials](information/frontier_replay.json) · [Drawing source](information/frontier_plot.py)

A next experiment would let a small learned volume invent the state update
from examples. Compare it with the three-gate construction and a matched
memory control. Test whether a conditional reversal appears in the measured
transition table before naming the mechanism.
