# Volume descriptors

For choosing a volume's shape, wiring, and training controls, start with [How to develop a new volume](../DEVELOP_VOLUMES.md).

An experiment consists of a typed circuit and a set of input schedules and checks. A descriptor can be edited without editing the runner. Start with [the reflex](examples/reflex.json) or [the insulation comparison](examples/insulation.json). The examples compose smaller modules and reuse them across cases.

```sh
python volumes/engine.py volumes/examples/reflex.json --out /tmp/reflex.json --emit-js /tmp/reflex.mjs
node volumes/engine.mjs /tmp/reflex.json
python volumes/check_engine.py
```

With no `--out`, the result gets a unique filename in `volumes/results/`. The JSON contains the flat schedule, external inputs by tick, checked outputs, and exact trace. JavaScript can interpret that same schedule. For repeated runs, `--emit-js` writes an ES module with one specialized runner per case. Pass a runner the numeric `timeline` returned by `prepare(program, timeline)` in `engine.mjs`.

The [reflex method note](REFLEX_METHOD.md) records how exact descriptors, measured ports, and the dynamic plant fit into the same experimental method.

## Capacitor volume

[The capacitor descriptor](examples/capacitor.json) holds bounded scalar charge in a delayed, insulated state. Each tick leaks a configurable fraction of the previous charge, adds signed current, clamps to capacity, and releases a fraction when the drain socket opens. The ports expose stored charge, release, leakage and signed spill. Use a positive capacity and keep the retention and release fractions in `[0, 1]`.

The pair example connects the first volume's release to a second volume through a one-tick socket. Set `link` to 0 for isolation or 1 for full transfer. Run `python volumes/capacitor_probe.py` for the fixed fixture and seeded rational checks, then pass the emitted result file to `node volumes/engine.mjs`.

The same descriptor defines `signed_trace`, a self-contained use of the capacitor for the existing reflex. It receives the signed sum of stimulus and relief plus the armed-state flag. Set capacity to twice the center for symmetric limits. The effective return in each regime is the retention plus the corresponding feedback gain. The defaults reproduce the stock reflex. Run `python volumes/reflex_capacitor_probe.py` in the project environment with NumPy and PyTorch to compare the compatible and passive settings.

## Streamed curve fitting

`python volumes/curve_fit_probe.py` builds an exact descriptor for a line or quadratic. The input arrives one sample per tick. Delayed product traces store the symmetric Gram matrix and the target correlations. Each coefficient gets the residual of one row, scaled by a fixed gain and fed back one tick later. The same row structure works with either basis, using quadratically many product traces in the number of features.

The probe compares fixed and fading traces to independent batch least-squares references, tests the square assembled in the graph versus a supplied square, and checks recorded predictions through both JavaScript backends. It uses NumPy and Node. Each query follows 96 solver ticks with sampling paused. The well-spread fixtures establish a scalar reference for a later spatial school. Supply `--replay-from volumes/results/curve_fit_<stamp>.json` to regenerate the method page's recorded toy.

### Shape and topology for the trained port

Choose the layout from the operation each part has to perform. Start with one product trace on a standard volume port, leaving the other traces and the readout exact. A short recurrent loop is a candidate for retaining the trace. When composing the full fit, use explicit sockets to bring the moments for one residual row close to its coefficient register. Add a time chain only where samples need to stay individually addressable. For signed, directional inputs, test paired mirrored channels with a shared local rule.

Use the [extrapolation school's orientation results](../cog_orient/RESULTS.md) to choose controls. Its time × derivative-order sheet did about as well as a line, and shuffled wiring improved prediction, possibly by shortening paths to the readout. Mirrored push-pull canals improved transfer to rotated gravity in the runs that trained, while three of six runs stalled. Compare candidate layouts with a simple line or loop, an alternative embedding of the same graph, and a rewired control. Match the ports, point and connection budgets, training schedule, and settling budget. Record input-to-readout path lengths as well as held-out error, settling time, and failures across seeds and density changes. Test unseen magnitudes separately from unseen directions.

## Descriptor version 1

| Field | Role |
|---|---|
| `modules` | Reusable definitions with named `inputs`, `nodes`, and `outputs`. An output names its type and source. |
| `entry` | The module exposed to experiment cases. |
| `nodes` | An `op` with ordered operands, or a `use` of a module with named input bindings. |
| `parameters` | Default compile-time values in a module, optionally overridden by an instance or entry case. `{"param":"name"}` can set a literal, a delay, a delayed initial value, or a forwarded parameter. |
| `cases` | Named runs with `ticks`, a schedule for each entry input, and optional exact output checks. Schedules use `default`, sparse one-tick `at` entries, and half-open `spans`. |

A connection can read an input with `"@stimulus"`, a node output with `"field.out"`, or a named output of a nested module. Use a link object such as `{"from":"field.out","delay":1,"initial":0}` to read an earlier tick. Missing history defaults to zero or false according to type. `{"value":"9/8"}` supplies an exact scalar constant. The current types are `scalar` (integers and rational strings) and `flag` (booleans). A half-turn on a scalar is a sign flip.

The compiler checks reachable module interfaces, parameter wiring, port types, delays, and same-tick dependencies before execution. Delayed feedback can form cycles. Recursive module instances and same-tick cycles give compilation errors. Same-tick pass-through sockets are resolved to the producer's slot. The runner uses a flat order and a bounded delay buffer. Capturing a trace still uses storage proportional to the recorded ticks and outputs.

Python uses exact rational arithmetic as the reference. Both JavaScript backends use `Number`. Compare traces when a threshold depends on values close to its boundary. The interpreter is useful for inspecting a portable artifact; the specialized backend removes per-operation interpretation on the tick loop.

### Graph and scheduling

`Compiler.elaborate()` returns a typed graph with named ports, link delays, and initial values. `schedule(graph)` lowers it to the existing version-1 execution schedule. Use `--prune-dead` to drop operations outside the dependency closure of the declared outputs. The pass follows delayed links, validates same-tick cycles across the full graph, and keeps the declared input interface.

The [one-bit latch](examples/latch.json) compares two histories followed by identical input. Its write pulse reaches the latch one tick later. Pruning keeps that pulse and the stored bit, removes one unused delayed operation, and shrinks the schedule's history depth from six ticks to two.

```sh
python volumes/engine.py volumes/examples/latch.json --prune-dead --out latch-pruned.json --emit-js latch-pruned.mjs
node volumes/engine.mjs latch-pruned.json
```

## Optional native smoke test

This benchmark generates C++20 for the scalar examples and checks its outputs against the saved Python traces. It uses GNU C++ for the recorded benchmark and leaves the main runner independent of a native compiler.

```sh
work=$(mktemp -d)
python volumes/engine.py volumes/examples/reflex.json --out "$work/reflex.json" --emit-js "$work/reflex.mjs"
python volumes/engine.py volumes/examples/insulation.json --out "$work/insulation.json"
python volumes/bench/native_smoke.py --out "$work/native.cpp" "$work/reflex.json" "$work/insulation.json"
g++ -O3 -std=c++20 -ffp-contract=off "$work/native.cpp" -o "$work/native"
"$work/native"
node volumes/bench/native_smoke.mjs "$work/reflex.json" "$work/reflex.mjs"
```

The two runners consume a checksum from the same pulse sequence. C++ reuses a caller-provided trace buffer while JavaScript allocates a trace per run. Use the result as a smoke test of the existing schedule rather than a shelf-scale performance estimate.

## Shelf migration boundary

The prototype runs exact scalar primitives. Trained shelf parts still need a small adapter contract covering field shape and type, frame, density and weight identity, state layout, and numeric precision. A calibrated socket should carry a separate measured record (gain, delay, angular bias, silence and test range). Start with one relay and one multi-input field part, comparing against the existing Python and JavaScript reference runs before attempting a shelf-wide conversion.

## Compiler backlog

### Sanity checks for descriptor compilation

- **Static checks and Lean proofs.** Start with the exact scalar subset. Formalize tick and delay semantics in Lean and prove that flattening modules, resolving same-tick aliases, and dropping unreachable nodes preserve the declared output trace under the same initial conditions. Include delayed feedback, initial values, and mode assumptions in the statements. Reuse the [compiler conformance cases](check_engine.py) as executable examples.
- **Backend parity.** Compare tick-by-tick against the exact Python reference for rational and Boolean circuits. Declare tolerances for numeric backends and exercise thresholds, startup, reset, delayed feedback, and mode changes. Preserve field shape, frame, density, weight identity, and state layout when adapting trained parts.
- **Energy balance and calibration.** Compare activity, saturation, silent points, settling time, DC gain, port amplitudes, and error against the intended join. Check declared density and input ranges. Use twin runs with matched worlds and a one-tick nudge to compare propagation, latency, and recovery. Set bounds per task, including parts that deliberately retain state. [Energy diagnostics](../docs/energy/index.html)
- **Task ports and closed-loop behavior.** Name the signals a cut must preserve for each mode. For the fly, include `lean → level → steady` as well as the lift and yaw commands. Compare unquantized output curves, including gain and curvature, at multiple levels with the nuisance input held fixed. Check trajectories and task scores on held-out worlds.
- **Resource accounting.** Report which readout edges, recurrent blocks, and delay buffers the generated schedule removes. Record the change in executed updates and retained state. Credit runtime or memory savings when the emitted runner confirms them.

### Information-guided pruning

Use joint conditional leakage across the watched ports to rank declared cuts. Hold the intended signal fixed and vary the nuisance input. Record the probe grid, initial state, read times, and quantization widths. Separately measure intended information loss and check the task-port curves and closed-loop behavior.

Evaluate each cut on the current circuit, accept equal-leakage cuts that meet the task contract, and remeasure after each accepted cut. A surviving leak path can hide the effect of removing another. Validate the selected circuit on held-out runs before emitting it. Keep the original circuit available if validation fails. Record accepted and rejected cuts, their measurements, and the task mode each decision covers.

Acceptance cases:

- The four-path bench drops both split paths and one duplicate adder. It keeps the last adder even though removing it would also give zero measured leakage.
- A straight-line replacement can preserve all target bits while losing the original curvature. It fails the unquantized response check when that curvature is part of the task contract.
- The fly drops the unused lateral climb and turn readouts while preserving the measured task curves and trajectories. The fixed-speed biped drops the mark volume, while walk-to-mark retains it. The seeing bug retains the mirrored eye pass.

Report zero detected leakage with its tested ports, inputs, resolution, and timing. A proof about the exact descriptor semantics and a measured result for a trained volume each have their own scope. [Pruning bench](../docs/energy/index.html#pruning) · [Creature trials](../docs/energy/index.html#creature-cuts)

### Memory contracts for mini-schools

Define each school by its input and output ports, their timing and precision, and the lengths or nesting depths the task must handle. Choose the simplest model that can implement that contract. A school receiving velocity can use it directly, while a school receiving position samples may need the previous sample to estimate velocity.

| What the task requires | Reference model | Example |
|---|---|---|
| The current input determines the output. | Stateless mapping | Add two arrows presented together. |
| A fixed set of states summarizes the relevant history. | Finite-state transducer | A serial binary adder stores a single carry bit at any input length. |
| Pending items must be recovered in reverse order at arbitrary depth. | Pushdown transducer | Match nested calls and returns of two distinct types. |

Use a transducer for streaming outputs. For recognition tasks, regular languages allow finite memory, and pushdown automata recognize context-free languages. When the input explicitly marks calls and returns, use a visibly pushdown model. [Myhill–Nerode guide](https://web.stanford.edu/class/archive/cs/cs103/cs103.1264/guide_to_myhill_nerode) · [Visibly Pushdown Languages](https://www.cis.upenn.edu/~alur/Stoc04.pdf)

- **Test the need for memory.** Feed two different legal histories followed by the same continuation. If the task demands different outputs during the continuation, the school must distinguish those histories. One pair can rule out a stateless mapping. To rule out a fixed state count for arbitrary input lengths, give an unbounded family of pairwise distinguishable histories.
- **Test the claimed scale.** A bracket matcher with a fixed maximum depth can use finite state. Hold out deeper nesting for a stack school and document the family of histories that requires growing memory. Use the reference model to check traces at reset, at the declared output times, and at the boundaries of the input contract.
- **Enforce the school contract at compilation.** Record the reference model and its state interface in the descriptor. Keep required state and delays explicit. For exact artifacts, check conformance against the reference semantics. For trained volumes, compare held-out traces and unquantized output curves within declared tolerances. Use the entropy probe to look for sensitivity to histories the task treats as equivalent.

First acceptance cases are a stateless gate, a one-bit latch, and a two-type bracket matcher. Use paired histories in all three. The gate must give the same answer when only the prior history changes, the latch must distinguish the last write, and the bracket matcher must preserve nested type order at held-out depths.
