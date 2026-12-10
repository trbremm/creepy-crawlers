# Volume descriptors

An experiment consists of a typed circuit and a set of input schedules and checks. A descriptor can be edited without editing the runner. Start with [the reflex](examples/reflex.json) or [the insulation comparison](examples/insulation.json). The examples compose smaller modules and reuse them across cases.

```sh
python volumes/engine.py volumes/examples/reflex.json --out /tmp/reflex.json --emit-js /tmp/reflex.mjs
node volumes/engine.mjs /tmp/reflex.json
python volumes/check_engine.py
```

With no `--out`, the result gets a unique filename in `volumes/results/`. The JSON contains the flat schedule, external inputs by tick, checked outputs, and exact trace. JavaScript can interpret that same schedule. For repeated runs, `--emit-js` writes an ES module with one specialized runner per case. Pass a runner the numeric `timeline` returned by `prepare(program, timeline)` in `engine.mjs`.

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
