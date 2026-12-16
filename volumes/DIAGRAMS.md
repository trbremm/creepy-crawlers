# Shelf diagrams

Continue to the [substitution calculus](CALCULUS.md) to collapse memory, search for smaller diagrams and try a return wire that turns a steady signal into an alternator.

How much of a circuit can you erase from a drawing and still predict what comes out?

Follow the pulse from left to right. Each dot is one interaction with a trained part. The three lines leaving the first dot all carry the same sample. Only the bottom branch stores it for a tick.

```text
signal ──● R ── head ─┬──────────────────► first
                      ├──────● R ────────► second
                      └── ~ ─● R ────────► extra_tick
                          └─ Tail ─┘
```

The Feynman-inspired idea is to give each vertex a local rule, connect matching legs, then enclose a group of interactions and read it from the outside. Here a line carries a sampled signal. The diagram describes one circuit. There is no sum over alternative histories.

## Draw it in text

This is the runnable [relay drawing](examples/relay.diagram). `Tail` names the enclosed interaction. Its definition stays available when you need to open it.

```text
relay
part Tail x
    x~ -> R -> tip
    tip => out

part wire signal
    signal -> R -> head
    head -> R -> direct
    head -> Tail -> delayed
    head => first
    direct => second
    delayed => extra_tick
```

From the project root, try a pulse at tick 0, then quiet, then a late pulse.

```powershell
python -S -m volumes.diagrams volumes/examples/relay.diagram --ticks 5
python -S -m volumes.diagrams volumes/examples/relay.diagram --pulse -1 --ticks 5
python -S -m volumes.diagrams volumes/examples/relay.diagram --pulse 8 --ticks 13
python -S -m volumes.diagrams volumes/examples/fly.diagram --input tilt
```

The probe injects 0.625 on one input for one tick, along the first axis for arrows. All other inputs stay zero. Tick numbers start at zero.

## Rules for making a diagram

| Mark | Meaning |
|---|---|
| `relay` or `fly` | Choose one family for the drawing. The [board descriptors](boards/) bind the trained implementation and density. |
| `part P x y` | Start a local drawing with ordered incoming legs. The last drawing is the one you run. |
| `x -> R -> z` | One trained relay, dip64 in and out, relay_avg_s3 at density 1. |
| `x y -> A -> z` | One trained fly field adder, two arrow64 inputs and one arrow64 output, seed 1 at density 2. Operand order counts. |
| `x~` | Read the preceding sample of x, initially zero. A plain wire reads this tick. Each vertex also has its own internal dynamics. |
| `z => seen` | Expose a line at the boundary under the name seen. |
| `x -> Tail -> z` | Invoke an earlier drawing with one output named out. Each invocation gets its own state. |

Use identifiers made of letters, digits and underscores, beginning with a letter or underscore. Separate tokens with spaces. A hash starts a comment. Each line has one producer. Repeat its name to branch. Crossing lines do nothing. Only a vertex combines signals. Forward references work if every feedback loop contains an explicit delay. For example, inside `part loop x` in the fly family, write `x y~ -> A -> y` and expose `y => out`. Reset clears both the cells and the wire history.

The [fly example](examples/fly.diagram) shows independent paths and binary joins. The [reader](diagrams.py) translates drawings into [field boards](field_board.py). The existing compiler checks reachable parts and schedules them. This first vocabulary covers two homogeneous families. Mixing them would need an explicit conversion with a tested meaning.

## Fold, expand, challenge

To fold a region, name every incoming line and expose every outgoing line used elsewhere. Keep shared producers shared. Retain the ordered bindings, delay placement, initial state and cell identities. A single-output region can now become a named vertex. To expand, give its internal lines fresh names and reconnect the same boundary. A cut through two outputs still needs two visible legs. This reader only supports that at the outer boundary.

Try changing just the two lines inside `Tail` to move the register across the vertex.

```text
x -> R -> tip
tip~ => out
```

What does the outside observer care about? At each tick subtract a quiet run of the same drawing from the pulse run. Count the first absolute difference above 0.000001 as arrival. Compare the actual values separately.

| Read at extra_tick | Delay before R | Delay after R |
|---|---:|---:|
| Quiet at tick 0 | 0.000995 | 0 |
| Arrival for pulse at 0 | 3 | 3 |
| Corrected value at tick 3 | 0.550604 | 0.550392 |
| Arrival for pulse at 8 | 11 | 11 |
| Corrected value at tick 11 | 0.550329 | 0.550273 |

For these pulses, writing just “three ticks” answers the arrival question. It loses the distinction a more precise reader can see. Even a reader that subtracts quiet and asks “above 0.5505 at tick 3?” gets opposite answers. That threshold illustrates the gap after observing it. No creature has been shown to need that precision.

Run `python -S -m volumes.test_diagrams` with the supplied drawings unchanged. Folding matched the flat board exactly on all three outputs for 3 × 24 ticks. Both drawings also passed their saved startup and reset references. These are fixed inputs on one realization per family. For another substitution, state the reader, input histories, reset conditions and tolerance before discarding detail. [Research record](../log/2026-12-14/0224-when-can-a-shelf-diagram-shrink-to-one-vertex.md)
