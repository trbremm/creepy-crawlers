# Volume descriptors

The [DrFrankenstein brain builder](BUILDER.md) links reusable modules, builds drawings and robot genomes, and packages the compiler with its offline brains.

Draw a circuit in [shelf diagrams](DIAGRAMS.md), fold a branch into one vertex and try sliding a delay past a trained relay.

Use the [Pascal growth director](PASCAL_DIRECTOR.md) to investigate where a branching relay pulse changes shape.

Start with the [DrFrankenstein quickstart](QUICKSTART.md) to compile, replay and stream a latch, a trained relay or the five-cell fly board. The lower-level scripts below still accept their original formats.

[Shelf diagrams](DIAGRAMS.md) shows how to fold a branch into one vertex and test what happens when a delay moves past a trained relay.
The [DrFrankenstein brain builder](BUILDER.md) links reusable modules, builds drawings and robot genomes, and packages the compiler with its offline brains.

[Pascal growth notebook](PASCAL_DIRECTOR.md) · [Simulated BOLT braking experiments](bolt_pascal/README.md)

[DrFrankenstein builds and replays](QUICKSTART.md) · [Tensor wiring](TENSOR_IR.md)

[Build and verify a Godot controller](GODOT.md) from the existing fly board.

`python -m volumes` is the one command line: `build`, `verify`, `run` and `native`. It writes the portable artifact below for the exact scalar descriptors and the frozen fly, and a DrFrankenstein artifact for the trained field and mixed boards (`--target drf` forces one; see the [DrFrankenstein quickstart](QUICKSTART.md)). `verify` reads both formats; `run` and `native` take DrFrankenstein artifacts. `python -m volumes.drf` remains as an alias.

For choosing a volume's shape, wiring, and training controls, start with [How to develop a new volume](../DEVELOP_VOLUMES.md).

## Build and verify the exact latch

From a clean checkout, run these commands at the repository root with Python
3.10 or later. They use only the standard library. Choose a fresh output path.

```sh
python -m volumes build volumes/examples/latch.json --out latch-artifact.json
python -m volumes verify latch-artifact.json
```

Verification reports `early_write, tick 0, held = false` and
`early_write, tick 1, held = true`. The write arrives at tick 0. The set
connection reads the pulse from the previous tick, so it sees its initial
`false` on tick 0 and sees the write on tick 1. In `quiet_history` the first
two outputs are both false. For a same-tick comparison, copy the descriptor,
change the `state` input `set` to `"pulse.out"`, and change the
`early_write` tick 0 expectation to `true`. Build to a new path and verify.

Build compiles the schedule and expands the input timeline. Verify executes
that timeline from fresh state and compares the declared expectations with the
observed outputs. A failed comparison identifies the case, zero-based tick,
port, expected value, and observed value, and exits nonzero. The artifact
contains everything needed for replay with the exact runner.

### Public artifact version 1

The top-level JSON object has `"format": "volumes-artifact"`,
`"version": 1`, `"kind": "exact-scalar"`, and a nonempty `cases` array.
The artifact version is independent of the descriptor and execution schedule
versions. Verify rejects unsupported artifact or schedule versions.

| Field | Version 1 meaning |
|---|---|
| `cases` | Ordered records with a unique `name`, a `program`, an input `timeline`, and `checks`. Each case can have a separately compiled schedule after applying its parameter overrides. |
| `program` | Version 1 flat schedule. `names` lists the internal slot names in slot-index order. `inputs` and `outputs` are ordered arrays of `[port, slot, type]` rows in entry declaration order. Output traces follow the output array order. JSON object member order has no effect on replay. |
| `program.steps` | Runnable steps in dependency order, each `[destinationSlot, operation, operands]`. An operand is `[sourceSlot, delay, initial]`. A source slot of `-1` supplies the constant stored in `initial`. Otherwise the operand reads that slot at tick `t - delay`, with `initial` used for every tick where `t < delay`. |
| `program.depth` | Number of retained tick frames, equal to one plus the largest scheduled delay. |
| `timeline` | One row per tick, starting at tick 0. Each row assigns every input slot once using `[slot, value]` pairs. External slot assignments happen before the scheduled operations. Outputs are sampled after the operations for that tick. |
| `checks` | Array of `{tick, port, equals}` records from the descriptor. Verify compares exact values at those named ports and ticks. A case with an empty array replays without output assertions. |

Both port types are single values with shape `[]`. A `scalar` is an exact
rational. Compiled values are decimal integer or reduced fraction strings,
such as `"-2"` or `"9/8"`. A scalar expectation may also be a JSON integer.
A `flag` is a JSON Boolean. Each case starts at tick 0 with empty history.
Before a delayed source has history, each link uses its own initial value.
The compiler supplies zero or false when the descriptor omits it. The latch's
feedback and delayed set links both start false. Its reset input is active
on the current tick and overrides both set and hold.

The existing fly runner consumes the separate `field-board-v1` bundle described
below. Its `arrow64` port shape is `[2]` with binary64 components. The
bundle identifies the selected weights by kernel, seed and density and carries
the actual weight arrays and integration constant `alpha`. The fly's
`level` reads `lean` from the previous tick and `steady` reads `level`
from the previous tick, each starting with a zero arrow.

## Build and verify the frozen fly

Run from the repository root with Python 3.10+ and Node.js 22 on PATH.
Choose a fresh artifact path.

```sh
python -m volumes build volumes/boards/fly-frozen.json --out fly-artifact.json
python -m volumes verify fly-artifact.json
python volumes/check_artifact.py
```

The version 1 `trained-fly` artifact carries the ordered board schedule,
selected `part` (kernel, seed, density, alpha and weights), `weight_sha256`,
`atol` and one replay case. Verify checks SHA-256 over Python's UTF-8 compact
JSON encoding of `part` with sorted keys and no non-finite numbers. The
declared digest and the computed digest must both match the pinned checkpoint.
The frozen example is seed 1 at 1× density. The existing `boards/fly.json`
is the 2× deployment example for the separate field-board commands.

The replay uses named `arrow64` inputs and outputs, each an array of two
binary64 values. Each timeline row provides `inputs` and a Boolean `reset`.
Tick numbers in checks are zero-based across the case. Verify checks both
components of every output per tick against the recorded arrows, with an
absolute tolerance of `1e-12` and no relative tolerance. Before tick 12, an
explicit reset discards the board's delayed arrows and all five cells'
recurrent state. `level` reads the previous tick's `lean`, and `steady` reads
the previous tick's `level`. Both delayed links start at `[0, 0]` after reset.

Build uses the field-board compiler from main's backend work
(`fce220d5`). Verify runs the full two-axis CPU emitter from `0105355b` in
Node. It emits locally from the checked weights. The replay stores independent
stock-toy outputs for the first 12 ticks of each of the measured worlds 751
and 787. To reproduce the fixture, run
`node volumes/bench/capture_fly_artifact.mjs <new-fixture.json>`.
The capture checks the original 20,000-tick input fingerprint for each
world before saving its prefix. See the [compiler backlog](BACKLOG.md)
for the next deployment and part reuse work.

## Descriptor scripts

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

### Static feedback analysis for field boards

The read-only `criticality_report.py` pass compiles a fly field descriptor, reports strongly connected inter-part components including delayed links, and analyzes the trained cell's local dynamics with its two inputs held at zero by default. Use `--input A_X A_Y B_X B_Y` to choose another constant input:

```sh
python volumes/criticality_report.py volumes/boards/fly.json --seed 1 --out fly-modes.json
python volumes/check_criticality.py
```

Starting from zero state, the pass searches for a fixed point or period-two orbit. It reports the linearized spectral radius and largest singular value over that orbit's period, the standard output arrow at each phase, and a finite-difference derivative check. It reports no spectrum if neither orbit is found. The analysis does not modify weights or the compiled graph. Its result applies to that particular clamped input, starting state and exported point placement: it does not prove global stability, detect all attractors, or include feedback through the animal and world. [Three-checkpoint result](../log/2026-12-11/2321-static-compiler-pass-finds-fixed-and-cyclic-fly.md).

For input-driven transient analysis, the BOLT replay tools use the archived exact sensory circuit and frozen shelf effort fields. They resolve a Git revision locally, read the archived data from that revision and write new outputs without overwriting existing files:

```sh
python volumes/bolt_effort_replay.py --revision 26e39a4f --out bolt-replay.json
python volumes/bolt_effort_boundaries.py --revision 26e39a4f --out bolt-boundaries.json
python volumes/bolt_effort_twin.py --revision 26e39a4f --out bolt-random-twin.json
python volumes/bolt_effort_worst_direction.py --revision 26e39a4f --out bolt-singular-twin.json
python volumes/bolt_effort_input_response.py --revision 26e39a4f --out bolt-input-twin.json
python volumes/check_bolt_effort_replay.py
```

These are fixed-input replays, not live physical BOLT tests. The exact comparator and latch are handwritten references, and the effort field is a distinct leaky memory. The state-direction test measures one-step singular values and finite-time perturbation gain; the input-response test injects a brief signal at the actual field port. Neither test establishes a critical transition or learned bodily awareness. [Evidence comparison](../log/2026-12-11/2341-bolt-evidence-replay-exposes-distinct.md) · [state directions](../log/2026-12-11/2346-bolt-worst-local-directions-amplify-transiently.md) · [input direction](../log/2026-12-11/2348-bolt-sensory-aligned-perturbations-fade-in-the.md).

Run `python volumes/schedule_report.py volumes/examples/insulation.json` for a deployment report on each pruned case. Each node lists its immediate same-tick predecessors. Nodes in a level can run together, and each node may start as soon as its own predecessors finish. This assumes one tick at a time with previous history available throughout the tick.

By default the report counts operations. Pass `--costs target.json` to weight the critical path with measured nanoseconds. Supply a positive cost for every emitted operation, optionally overriding individual node paths (for example `{"copy": 1, "mul": 3, "add": 2, "root/right/leak": 5}` contains illustrative weights for insulation). The weighted path estimates an ideal latency floor with unlimited workers and no dispatch or contention. To measure two independent deployed fly field kernels locally, run `node volumes/bench/field_pair.cjs`. It checks both output traces and prints per-seed p99 tick times.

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

See the [prioritized compiler backlog](BACKLOG.md) for milestones and acceptance checks.

## Deployment

### Deploy the fly's five trained field adders

The [fly board](boards/fly.json) selects one exported weight set by seed and density. Each `fly_field_adder` takes two `arrow64` inputs (two binary64 components each) and emits one arrow. A cell owns one recurrent binary64 value per neuron. Reset zeros that state and the delayed port history. All five cells share the trained weights. The board accepts the eight scaled drive vectors from the controller and exposes the five named outputs. The eyes, optional brake, sensor scaling and wing controls run in the host.

From the repository root, choose unused output paths and run:

```sh
python volumes/field_board.py volumes/boards/fly.json board.json
python volumes/schedule_report.py volumes/boards/fly.json
node volumes/bench/fly_replay.cjs board.json replay.json
python volumes/bench/fly_torch.py board.json replay.json
```

In Node, instantiate `new FieldRunner(board)` from `volumes/field_runner.cjs` with the parsed bundle. Call `step(drives)` once per controller tick and `reset()` for a new flight. The bundle includes all selected weights. The replay compares every named output against the shipped browser controller, then times the Node CPU runner. The PyTorch benchmark exercises the same one-tick board with matching CPU-resident drives and host-visible outputs.

### Select a backend for a batched PyTorch board

Use the replay from the fly-board example to calibrate the deployment machine. The following commands measure p99 from CPU-resident input through CPU-visible output. Each batch size gets three paired runs with 50 warmup and 200 measured ticks per backend per run. Calibration uses one CPU thread.

```sh
python volumes/bench/fly_crossover.py board.json replay.json calibration.json
python volumes/bench/fly_crossover.py board.json replay.json validation.json --validate calibration.json --sizes 64 72 88 104 120 136 152 168 184 200 216 232 248 256
```

In a Python application with `volumes` on its import path:

```python
import json
from pathlib import Path
import torch
from torch_board import BatchedBoard

torch.set_num_threads(1)
board = json.loads(Path("board.json").read_text())
profile = json.loads(Path("calibration.json").read_text())
runner = BatchedBoard.deploy(board, batch=128, profile=profile)
with torch.inference_mode():
    outputs = runner.step(drives)  # CPU float64 [batch, declared inputs, 2]
```

The picker selects once when the batch starts, so recurrent state stays on one device. The cutoff is the lowest sampled size in the consecutive upper range where CUDA wins a majority of rounds and its median paired p99 is at least 10% lower. CPU is the fallback outside the calibrated range, when CUDA is unavailable, or when the board, host or runtime fingerprint differs. Recalibrate after changing the kernel, hardware, precision, thread settings or transfer pattern.

### Deploy the sparse native CPU runner

The [C++ runner](native/field_board.cpp) compiles the trained board into a shared library. Every fly owns separate state for its five cells. The library stores one copy of the binary64 weights and walks the incoming connections of each recurrent neuron in export order. Field-input neurons take their values directly from the drives. Each tick reads delayed arrows from the previous output buffer.

Run these commands from the repository root. On Windows, use an x64 Visual Studio developer shell. On Linux or macOS, set `CXX` to a C++17 compiler or use the default `c++`.

```sh
python volumes/native_board.py board.json
python volumes/bench/fly_crossover.py board.json replay.json three-way.json --native --sizes 1 4 8 16 32 48 64 80 96 128 192 256
python volumes/bench/fly_crossover.py board.json replay.json three-way-check.json --native --validate three-way.json --sizes 1 8 24 48 56 64 72 80 88 96 112 128 192 256
```

Pass the loaded three-way profile to `BatchedBoard.deploy` as above. The picker uses native at a sampled batch size when its median paired p99 is at least 10% lower than each PyTorch backend. Below the CUDA cutoff it retains an established native choice while native p99 stays within 5% of PyTorch CPU. This avoids switching CPU implementations for a near tie. Between sampled sizes both neighbors must qualify. Otherwise it applies the calibrated PyTorch CPU/CUDA rule. The profile checks the native library digest at startup. After rebuilding the library, recalibrate to use the new binary. Earlier two-backend profiles still work.

The [Ryzen 7 3750H / GTX 1650 deployment profile](results/fly_deployment_3750h_gtx1650.json) combines the first two sweeps on the seed-1 density-2 board. With the matching library and thread settings, it selects C++ for 1–79 flies and CUDA for 80–256. With the same host profile and a missing or different native binary it uses PyTorch CPU below 80. Selection happens once at board construction.

Python callers may also instantiate `NativeBoard(board, batch)` from `volumes/native_board.py`. The library itself has a [C interface](native/field_board.h) and accepts caller-owned host buffers. The Python wrapper passes a contiguous CPU float64 tensor and allocates an independent output tensor per tick. Both the wrapper call and output allocation are included in p99.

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
