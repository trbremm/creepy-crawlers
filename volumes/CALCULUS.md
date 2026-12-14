# Which wire can disappear?

[How much history does the relay need?](HISTORY.md) follows the counterexample through ten ticks and constructs minimum finite diagrams for three readers.

Put a finger over the lower wire. Can the upper reader tell?

~~~text
             ┌───────────► first
 x ──● copy ─┤
             └── half ───► return       half(x) = −x
~~~

Erase the half turn. For every possible stream of signs the upper reader still
sees exactly x. Now connect the lower wire back to x through one tick of
memory, initially +1. The original sings **+ − + −**, the substitute holds
**+ + + +**. Returning the upper wire gives two steady signals. We changed
the cause of tomorrow's input, without changing today's answer.

Try changing the return lane from 1 to 0 in a Python shell at the repository root.

~~~python
from volumes.substitution import mirror, fork, returned, first, witness, fold

a, b = returned(mirror, 1), returned(fork, 1)
print(a.run("...."), b.run("...."))
print(witness(a, b))                       # ('.', '.') means two clock ticks
print(witness(mirror.then(first), fork.then(first)))  # None, exhaustive
box = fold(a, "alternator")
print(box.vertex.run("......"))
original, state = box.expand("...")
print(original.step(state, "."))
~~~

Run the [experiments](substitution.py) and [checks](test_calculus.py) with

~~~powershell
python -S -m volumes.substitution
python -m volumes.substitution --attention
python -m unittest volumes.test_calculus volumes.test_memory_classes volumes.test_diagrams volumes.test_tensor_ir
~~~

Only the attention experiment requires PyTorch. The finite layer is Python.
The [field drawing syntax](DIAGRAMS.md) still runs the original trained boards.

## A boundary is a promise about experiments

A vertex has ordered input and output alphabets, a reset state and a deterministic
tick rule `(s, x) ↦ (s′, y)`. A symbol can be an entire tuple of simultaneous
samples. A wire carries one sample per tick. A branch copies that sample.
A register remembers it. A reader can itself be a vertex with memory.

Specify units, orientation, leg order, tick, initial fill, allowed histories,
interventions, reader and comparison before making a cut. The [finite code](calculus.py)
checks ordered alphabets using Python equality, so use explicit tags for distinct
meanings with equal values. It cannot infer units or find a hidden side channel.
State must be hashable, complete and immutable. Include a clock phase or random
input explicitly when needed. A reset here starts a whole new run.

**Full equality** means the same output word on every finite input word from reset.
**Equality for C** means full equality after composing with C. Close any returns
that bypass C first, or expose them as outputs in the comparison. A second
consumer adds an observation. A probe that can intervene inside the box changes
the boundary. The checker allows every word over the declared alphabet. Model a
restricted source as part of the assembly if it constrains successive inputs.

**Replay agreement** names the actual words and the metric. A tolerance is a
budget. For example 0, 0.09 and 0.18 show why two successive 0.1 matches cannot
be chained as an equivalence. With a downstream Lipschitz bound L and a second
approximation of size δ, the triangle inequality gives Lε + δ. A threshold
needs a margin greater than the propagated error. Feedback needs a bound over
time or a new check on the whole loop.

## Operations that earned a rule

| Move | What makes it valid | What to try breaking |
|---|---|---|
| Name and reopen | Capture every crossing leg, shared instance, register and initial condition. The original drawing remains executable. | Duplicating a shared stateful producer with different drives changes its history. |
| Series `a.then(b)` and parallel `a.beside(b)` | Join matching ordered alphabets at the same tick. Pair independent states. Identity and reassociation preserve behaviour up to tuple regrouping. | Two parallel registers driven oppositely must remember different signs. |
| Substitute | Full equality survives deterministic causal contexts using only those ports. Equality for C permits replacement behind C, including further processing of C's output. | A bypass to another reader or return invalidates the argument. |
| Swap and reflect | A signed half turn preserves magnitude and squares to identity. Swapping the two outputs of (x,−x) equals reversing its input. | Swapping alone reverses the first sign. Operand symmetry of a learned adder needs its own test. |
| Slide a delay | For a pure sample map f, feeding Dᵤ into f equals feeding f into D with fill f(u). At tick zero both emit f(u), then both emit f of the preceding sample. | Negation with unchanged +1 fill fails immediately. A recurrent relay also advances its hidden state on the fill. |
| Close a loop | `close` stores the output bundle, reads a selected leg next tick and combines it with an external event. Full equality preserves that bundle inductively. | No instantaneous fixed point is assumed. The first-reader counterexample above defeats premature projection. |
| Forget memory | Merge reachable states only when every input yields the same observed output and leads to the same successor class. | A sticky OR bit and wire agree on 01. On 10 they emit 11 and 10. |

For a full substitution proof, induct on ticks. Equal external histories and
equal earlier returns give identical current drives. Full word equality gives
the same output, including the next return. This also covers a downstream
controller that chooses the next event from previous answers. Simultaneous
algebraic loops, shared mutable resources and unmodelled physical coupling fall
outside the argument.

## Two different ways to zoom

The named Tail in the original drawing hides detail while keeping the implementation.
A **quotient** can actually discard memory. Starting with one class, split states
by their output and successor class for every input until stable. Each split has
a distinguishing continuation, by prefixing one event to a previous distinction.
At stability induction proves that no continuation separates members. Thus the
reachable quotient has the fewest deterministic states for this boundary.
That says nothing about the cheapest hardware. The separate product search
returns a shortest distinguishing word or exhausts the reachable pairs.
A state limit aborts the claim. Both algorithms reuse [memory_classes](memory_classes.py).

A two-tap shift line has four reachable sign pairs. Expose both taps and all
four survive. Read only the newer tap and two classes suffice, exactly one
register. Under a uniform distribution on the four states the discarded bit
is real information. It has no effect on future first-tap answers. Both signed
fanouts above likewise carry one bit for fair x, yet the same return socket
uses it differently. Entropy alone cannot label a wire.

The compiled [latch](examples/latch.json) has 245 reachable configurations on
eight input symbols. Its two-class table runs as a vertex. The regression
reopens it after write, hold, reset and write and checks all eight possible
next events. Keep the original and the input history or a snapshot for exact
restoration. A class number alone cannot recover discarded details. Folding
again preserves behaviour. This is a finite coarse graining with a specified
observer. We have no scale law for successively larger neural boards.

## Finding a substitute on the shelf

The [frozen transformer branch](../transformer_shelf/radial.py) selects a when
f is zero and b when f is one. Compute its table on all eight triples. Build
two copies, with the inner output decoded to a bit before the outer call.

~~~text
B(f, B(f,a,b), b)   ↦   B(f,a,b)
~~~

The search enumerates three bare wires and all 27 ordered one-switch wirings
with repetition. Copy and routing are free. Only (f,a,b) passes at each of
seeds 11, 29 and 47. For f=0 the inner and outer both select a. For f=1 the
outer selects b irrespective of the inner result. This proves the rule for
the observed binary tables over all streams. The maximum final pre-threshold
score gaps were 2.760, 3.612 and 3.039 respectively. The same rewrite fails
for a score reader. Counts are calls, with no speed claim.

One more adapter makes the same switch a geometric half turn. Encode the sign
as f = [x > 0], supply leaves 1 and 0, decode by 2b−1. For all three tables
both the open sign comparison against [engine.half](engine.py) and the closed
alternator pass. The measured tables are specific to these frozen CPU runs.
The exhaustive argument assumes those decoded maps repeat at each tick.

## Where the volume resists compression

Compare relay_avg_s3 at density 1 to a register filled with zero. Read −1 at
or below −0.3, +1 at or above 0.3, zero otherwise. This illustrative reader
was fixed before testing. Six reset histories gave 80 matching decisions,
including twelve quiet ticks after each stimulus. The largest raw gap was
0.262400. Then change only the predecessor.

| Tick 0 | Tick 1 | Tick 2 input | Relay at tick 2 | Register | Decisions |
|---:|---:|---:|---:|---:|---|
| 0 | −0.3125 | 0 | −0.350945 | −0.3125 | −1, −1 |
| +0.3125 | −0.3125 | 0 | −0.299236 | −0.3125 | 0, −1 |

Across all 49 ordered pairs from 0, ±0.25, ±0.3125 and ±0.625 the register
missed three tick-2 decisions. Three of the 42 nonzero predecessors changed
the answer relative to zero. A static function of the previous sample alone
cannot explain both rows. This establishes history dependence at the reader.
It does not identify a cell mechanism or the memory length needed in general.
The recurrent volume uses [FieldRunner](portable.py) replay, outside the finite
proof engine. No live animal or trained replacement was tested.

## What came from the analogies

[Diagrammatic perturbation theory](https://muellergroup.lassp.cornell.edu/Basic_Training_Spring_2013/Field_Theory_files/nayak_notes.pdf#page=55)
suggested keeping external legs when hiding interactions. Each drawing here
runs one circuit. There is no sum of amplitudes over drawings.
[Selinger's string diagram survey](https://arxiv.org/abs/0908.3347) suggested
series, parallel and symmetry with explicit types. Our feedback requires time.
[Burgess on effective theories](https://arxiv.org/abs/hep-th/0701053) suggested
asking which distinctions survive a chosen resolution. Repeated reduction
borrows a question from renormalization. Here changing the reader changes
what survives, and a return path can make a discarded distinction relevant
again. No physical renormalization transformation is claimed.

[Predictions, dissent and measurements](../log/2026-12-14/0236-substitution-at-a-shelf-diagram-boundary.md)
