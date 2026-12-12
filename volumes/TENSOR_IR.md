# Wiring sentences for DrFrankenstein

The hardware design idea here is **elaboration**. An author connects instances
through typed ports. The compiler resolves names and local scopes, checks
same-tick dependencies and produces a schedule. A zero-initialized register
reads the previous tick. The trained cell can also have its own response lag.

## Try it

- Run `python -S -m volumes.tensor_ir` for two replay-checked JSONL examples.
- Run `python -m volumes.tensor_demo` for the CPU PyTorch edit.
- Run `python -S -m unittest volumes.test_tensor_ir` for the portable checks.

## volume-wiring-v1

A batch has axes [candidate, module, sentence, field]. Each candidate stacks
one root and up to seven unary children (input x, output out), each instantiated
once. Each module has at most 40 rows. Pad to the longest module in that
candidate. Group equal shapes for batching. Signal values stay in the runtime.

| op | target | source A | delay A | source B | delay B |
|---|---|---|---|---|---|
| 0 padding | 0 | 0 | 0 | 0 | 0 |
| 1 relay | 0 | slot | 0/1 | -1 | 0 |
| 2 field adder | 0 | slot | 0/1 | slot | 0/1 |
| 3 instance | child index | slot | 0/1 | -1 | 0 |
| 4 output | port index | slot | 0/1 | -1 | 0 |

Indices start at zero. Slots start with ordered inputs, then one per cell or
instance row. Number nodes on first encounter from ordered outputs, visiting
operands left to right. Number children at their first call before following
the caller's operands. Emit output rows last, then padding. Forward references
are legal. Execution order comes from the compiler. This normalizes internal
renaming and declaration order while preserving hierarchy and operand order.

## Training boundary

Give a model the task description and ordered contract. Predict only the target.
Use separate categorical heads for operations and delays, and pointers into
local slots and child definitions. Mask padding in the loss. A learned module
embedding could help select a child. Keep its exact interface and timing
available for checks. IDs have no distance metric.

For a candidate JSON array use loads, then decode(task, rows), then
artifacts.build(spec). Select the task independently. Decode checks canonical
structure and compiles. Build replays the fixed reference at startup and reset.
Only the two homogeneous boards are covered. The two demo contexts alone
underspecify behavior. Before training, add explicit behavioral requests and
many independent circuit families. Keep variants of each family in one split.

The demo summarizes each unary relay child by its earliest structural path
from x to out. Each relay costs one tick, each register one more, each call
costs its child's summary. This lower bound assumes a shared layout and finite
paths. Compare pulse against quiet at the same tick to measure signal arrival.
Removing the child register moves extra_tick from 3 to 2. Quiet startup already
diverges at tick 1 because zero input produces a small nonzero relay output.

Next try two children with equal latency and different gain. Check whether a
parent can detect the substitution. This tests what a timing summary omits.
