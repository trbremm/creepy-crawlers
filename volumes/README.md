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
