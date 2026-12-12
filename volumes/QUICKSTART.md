# DrFrankenstein volume quickstart

Use Python 3.10 or later in the repository root. Portable builds and verification use only the standard library. Choose new output names. The compiler checks the descriptor and replay before writing each JSON file.

## Watch a pulse travel

~~~powershell
python -m volumes.drf build volumes/boards/relay.json --out relay.json
python -m volumes.drf verify relay.json
'{"signal":0.625}','{"signal":0}','{"signal":0}','{"signal":0}' | python -m volumes.drf run relay.json
~~~

Compare the [wiring](boards/relay.json) with what you see. All three ports start near 0.001 because these are learned cells with biases. Measured against an otherwise identical quiet run, the pulse changes the first output at tick 1, the second at tick 2 and the extra-delay branch at tick 3. The second relay reads the current first output. The third reads the previous first output. All three have their own activity.

The [shelf](SHELVES.md) checkpoint is relay_avg_s3, density 1. Its one input is a signed dip in local x. The writer projects (x, 0) onto the 16-point field ring. The one learned slice has 16 points and the reader returns only its x component. Each instance stores 32 binary64 activities. The build checks the ready flag, hold, job, lag and SHA-256 of the checkpoint against [the export](boards/relay.weights.json). These are separate one-slice cells with explicit joins. A continuous long relay strand would have different neighbourhoods.

## Change a connection

~~~powershell
python -m volumes.drf build volumes/examples/latch.json --out latch.json
python -m volumes.drf verify latch.json
'{"write":1,"reset":false,"extra":0}','{"write":0,"reset":false,"extra":0}' | python -m volumes.drf run latch.json
~~~

The latch reports false at tick 0 and true at tick 1. In a copy of [latch.json](examples/latch.json), replace the entire value of the set input on the state node with the string `"pulse.out"`. Rebuild that copy. The compiler rejects the unexpected early write with `early_write: tick 0, port held: expected False, observed True`. The original checks make a timing change visible.

Scalar cases retain exact rational arithmetic and Boolean flags. Supply integers or rational strings for numbers. The scalar runner uses the first parameter case unless you pass `--case NAME`. Every input must be present on every line, including unused declared inputs. A line containing JSON null clears all state and history without producing a tick. The latch's reset port is an ordinary input on a tick.

## Build the five-cell fly

~~~powershell
python -m volumes.drf build volumes/boards/fly.json --out fly.json
python -m volumes.drf verify fly.json
~~~

The [fly](boards/fly.json) uses seed 1 at density 2. Each cell has 96 binary64 activities. Each named input and output is a pair [x, y] in the controller's arrow frame. The inputs in order are eye, flow, tilt, halt, height, vz, heading, yawRate. Outputs are lean, level, steady, climb, turn. Supply already scaled controller drives. The host provides sensors, body physics and motor commands.

## Produce a CPU library

Use a C++17 compiler on PATH. On Windows run these commands from Visual Studio x64 Developer PowerShell. On Linux and macOS the default compiler is c++ and CXX can select another executable.

~~~powershell
python -m volumes.drf native relay.json --out relay-native
python -m volumes.drf native fly.json --out fly-native
~~~

Each fresh directory receives a shared library, [C header](native/field_board.h) and manifest. Check that the command succeeded and the manifest exists before using the library. It records the binary hash, weight identity, ordered ports, component count, precision and measured batch-one replay error. Treat the library as a controller called by a host. It has no application entry point.

Call field_create with the batch size. Each field_step advances one tick using separate contiguous input and output double buffers shaped [batch, ports, components]. A relay has one component and a fly arrow has two. Serialize calls per handle, use field_reset between creatures and release with field_destroy. Native schedules support current external inputs, earlier cells within this tick and previous-tick cells. More general delays remain portable-only. Changing the native source changes the backend identity. Rebuild and remeasure cached deployments before relying on old performance profiles.

## What verification covers

Version 1 JSON artifacts bundle the compiled schedule, ordered ports, delays and initial values, weights for trained cells, reference inputs and expected outputs. Verification needs no original descriptor or weights. A SHA-256 checksum covers the payload including port order. It detects accidental changes and supplies no authentication. Use trusted artifacts. Each field replay starts with zero activity and zero history, then repeats after resetting the same runner. The absolute tolerance is 1e-10 per component. The checks cover fixed inputs, not live animal behaviour.

The default references are [two 24-tick relay traces](boards/relay.replay.json) and [two 20-tick fly traces](boards/fly.replay.json). For different wiring, pass `--reference path.json` to build with an independently checked fixture matching the selected part. The fixture lists the part, then named cases with ordered inputs and outputs per tick. The compiler accepts one kernel per trained board. The available adapters are the exported dip relay and the fly adders.

To regenerate the reference data separately, use new paths. The optional relay exporter needs NumPy and PyTorch. It evaluates a dense strip with the original sampled coefficients widened to binary64. The optional fly recorder uses Node and the shipped controller with both brake settings. It checks all 160 ticks per setting before saving excerpts. The lower-level field_board.py command writes the raw board format used by the existing JavaScript tools.

~~~powershell
python volumes/export_relay.py fresh-relay
python volumes/field_board.py volumes/boards/fly.json raw-fly.json
node volumes/bench/fly_replay.cjs raw-fly.json --fixture fresh-fly.json
python -S -m unittest volumes.test_artifacts
python -S volumes/check_engine.py
~~~
 
See [Wiring sentences](TENSOR_IR.md) for the nested tensor experiment.
