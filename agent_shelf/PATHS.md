# One zero changes the crossing

**A path exists for the next cue. A longer path between the original
states is still an open question.** A useful way around the problem is
to advance just one history by a cue that preserves the desired answer.

In the [frozen parity clouds](EMERGENCE.md), 001 and 010 both mean odd.
In two of those networks their average got every one of 4,096 sampled
continuations wrong. We kept the weights frozen and tried moving through
the surrounding 24-dimensional state cube.

![All six networks, with either end or both advanced by one zero](emergence/paths.svg)

Dark teal means high accuracy. Each column uses the same 4,096 new
continuations for every strip. We start at each of 65 equally spaced
locations and count a success only if the answer stays correct now and
after **each** of 29 more cues. A zero is the network's negative unit
input. It preserves the intended parity but takes a tick and changes
the state. It is an active input, distinct from silence.

## Try changing the time of one representation

Let A be the state after 001 and B the state after 010. For a state h
use Z(h) for one update with zero. We checked every binary continuation
of length zero through eight, 511 answers per starting point. At each
successful line we bounded the readout over **the whole segment** by
interval subdivision. A single observed wrong answer rejects a line.

| Endpoints of the line | Networks passing through eight cues |
|---|---:|
| A to B | 0/6 |
| Z(A) to B | 6/6 |
| A to Z(B) | 4/6 |
| Z(A) to Z(B) | 0/6 |
| Z²(A) to Z(B) | 6/6 |
| Z(A) to Z²(B) | 4/6 |

For the two original failures, seeds 442 and 446, advancing **either**
side alone also passed every long probe at every tested location.
Advancing both still gave a location with zero successes. Across the
six seeds the worst location on Z(A) to B passed 4,096, 4,096, 4,064,
4,043, 4,096 and 4,096 of the long probes respectively. The two imperfect
runs already had failures at an endpoint. The eight-cue result does
not extend automatically to arbitrary futures.

One important control is the spelling of the histories. **0010 is 010
with a leading zero.** Z(A) sits only 0.20–0.57 units from B in the six
clouds, compared with 6.49–7.58 before the change. A short line is easier
to traverse. But advancing the other side yields 001 versus 0100, with
distances 5.07 and 6.55 in the two original cases. Those longer lines
also worked. Simply letting both sides settle failed in every network.

## What happened to the curved paths?

The original question concerns continuous paths from A to B at a fixed
clock. We asked for correct parity at every step, a stronger requirement
than matching just the last output. We allowed hypothetical hidden states
inside the tanh cube. States reachable by finite binary histories from
reset are countable, so they cannot themselves contain a nonconstant
continuous path. The feasible paths here are state interventions.

For seeds 442 and 446, a straight line, bends through actual histories
100 and 111, and a curve obtained by interpolating the drives before
tanh all failed. Eight searches per cloud moved one, three or seven
bounded waypoints, using gradients of signed readout errors over short
continuation trees. Each failed the eight-cue test. We then used 16
segments, first solving a one-cue problem and increasing the horizon.

Both initializations in each cloud gave a continuous polygonal path
that preserved the current answer and either next answer. We checked
every segment with interval bounds. All four searches then failed at
the two-cue stage. The best sampled minimum signed scores there were
−0.103 and −0.915, where a positive score was needed. These are failed
candidate paths, not a proof of disconnection. The successful timed
route uses a **discrete** zero update followed by a continuous line.
It does not fill the missing continuous step from A to Z(A).

## An internal clock behind one answer

Repeated zero input gave a clue. After 128 zeros, A and B in seed 442
were 7.206 units apart. One further zero exchanged their positions to
numerical precision. Seed 446 did the same at a distance of 6.880. Both
positions read odd. In a separate twelve-tick input with a single one,
moving that pulse one place exchanged the late phases. Moving it two
places restored the phase. This describes the late state. Early answers
can be wrong, including the first positive cue alone in seed 442.

For these two networks we also checked local stability. Use the fixed
zero-input map and a box of radius 0.000001 in maximum norm around each
late phase. Six applications returned each box inside itself. Upper
bounds on the six-step derivative norm were 0.094 and 0.317 in seed 442,
0.247 and 0.417 in 446, rounded upward. The two original states entered
their respective boxes by 24 and 30 zeros. Each return has a unique
fixed point in its box. One zero maps that point inside the other box
and commutes with the six-step return, so it exchanges the two fixed
points. We have evidence for **two phases of the same stable cycle**
in each selected network. This does not establish that the phases must
belong to different components of the parity-correct region. Nothing
requires a correct point on a potential boundary to converge to either
phase. Other clouds need separate analysis. Seed 443, for example,
brought both histories to the same numerical state after 128 zeros.

## What a designer could try

Before combining two learned states, find a legitimate event that
preserves the intended answer. If the task permits the time cost, apply
it to one side and test the resulting states on the same futures. Check
the reverse direction and the both-sides control. In a moving body, a
delay may change the observation or miss a deadline. An explicit cue
may also be unavailable. Those conditions would invalidate this shortcut.

The next topological question is whether a route can cross the boundary
between phases while staying correct on **all four two-cue continuations**
and both one-cue continuations. A verified separating surface would be
strong evidence against such a route. Sampling more failed curves alone
cannot settle it.

## Reproduce the checks

Use CPU PyTorch and NumPy from the repository root. Start with the tests,
which replay both phase exchanges independently in scalar arithmetic.
They also verify the short polygons and the complete line bounds.

~~~text
python -m unittest agent_shelf.emergence.test_paths agent_shelf.emergence.test_reversal
python -m agent_shelf.emergence.phase
python -m agent_shelf.emergence.bridges
python -m agent_shelf.emergence.cycles
python -m agent_shelf.emergence.path_long
python -m agent_shelf.emergence.path_plot
~~~

The optional searches are `python -m agent_shelf.emergence.paths` and
`python -m agent_shelf.emergence.stages`. They rewrite saved waypoints.
The long probes use random seed 212000 plus network seed. The two
original networks guided the question. The other four checkpoints
provide comparisons from the same school. There was no retraining.

[Original attempts](emergence/paths.json) · [Staged polygons](emergence/stages.json)
· [Pulse and phase traces](emergence/phase.json) · [Interval results](emergence/bridges.json)
· [Zero cycles](emergence/cycles.json) · [Long probes](emergence/path_long.json)

### Scope of the numerical bounds

Take the exported floating-point endpoints and effective network parameters
as constants of a real-valued recurrence. The segment check encloses
each coordinate over a parameter interval. Propagate its centre by W
and its radii by |W|, add the input and bias, and bound tanh by monotonicity.
Keep the two possible inputs separate. Bound each signed linear readout
from below and subdivide any inconclusive interval. All 20 grid-passing
lines closed in at most 76 pieces each. No claim rests on treating a
failed certification as a wrong answer.

[The interval code](emergence/bridges.py) uses float64 arithmetic with
explicit padding. It evaluates tanh at x/64 by Taylor series for sinh
and cosh through powers nine and eight, then doubles six times.
For |x| up to 16 the omitted cosh tail is below 3e-13 before doubling.
The doubling map has slope at most two on this range. Padding of 1e-8
at each recurrent step covers truncation and ordinary floating-point
roundoff. [The cycle check](emergence/cycles.py) uses longer series,
tracks signed derivative products with absolute error bounds and uses
the variation bound 2 times the incoming radius for the tanh derivative.
It tests inclusion and contraction separately. These are padded numerical
bounds. They have not been independently machine-verified with directed
rounding. The long replay uses the original float32 implementation and
only tests sampled positions.
