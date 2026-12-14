# DrFrankenstein volume quickstart

[Five little nervous systems](../docs/volume/bodies.html) · [Body ports and budding engine](BODY_PORTS.md)

Use Python 3.10 or later in the repository root. Portable builds and verification use only the standard library. Choose new output names. `python -m volumes` is the one entry point: it writes DrFrankenstein artifacts for trained boards, and for a scalar descriptor such as the latch you ask for one with `--target drf` (without it you get the portable artifact of the [README quickstart](README.md), which `verify` also reads but `run` does not). `python -m volumes.drf` still works as an alias. The compiler checks the descriptor and replay before writing each JSON file.

## Grow a pulse clock

[Open the toy](../docs/volume/genome.html) locally. Try eight ticks, then ten.
The experimental request language accepts “Flash every N ticks” with even N from 4 to 16.
Choose a new directory for each build.

~~~powershell
python -m volumes grow "Flash every 8 ticks" --out pulse8
python -m volumes verify pulse8/circuit.json
1..17 | ForEach-Object { '{"open":false}' } | python -m volumes run pulse8/circuit.json
~~~

The lamp emits 1 at ticks 0, 8 and 16. Send `null` to restart. Opening the tip
with `{"open":true}` blocks the next transfer into the final cell.
The directory holds the growth recipe, trials including rejected candidates,
ordinary descriptor and executable artifact. The square grid, hinge search,
detector and cost rule are supplied by [the developer](genome.py).
Optimization runs at compile time. See the [experiment](../log/2026-12-13/1423-drfrankenstein-grows-a-folded-pulse-circuit.md)
for the long-delay control, replay and limits.

## Replace a running clock

Try the [compiled pair](results/metamorphosis8/child/morph.json) from the repository root.
The first four inputs run the toggle clock. The next five run a signed ring.

~~~powershell
$closed = '{"open":false}'
(@($closed)*4 + @('"swap"') + @($closed)*5) | python -m volumes run volumes/results/metamorphosis8/child/morph.json
~~~

Read the flash column as `100000001`. Change `'"swap"'` to `'null'` and
the restart adds a flash at tick 4. Or replace the input at tick 3 with
an opening. The packet dies and the swap preserves the silence.

~~~powershell
(@($closed)*3 + @('{"open":true}', '"swap"') + @($closed)*5) | python -m volumes run volumes/results/metamorphosis8/child/morph.json
~~~

To reproduce the compiler's choice, start with a separate toggle and ask
the compiler to grow alternatives. Use new directory names.

~~~powershell
python -m volumes grow "Flash every 8 ticks" --variant toggle --out parent8
python -m volumes evolve parent8 --out child8
python -m volumes verify child8/morph.json
~~~

The [selection record](results/metamorphosis8/child/selection.json) shows why the
10-operation toggle gave way to a 7-operation reversing ring. Opening only
at tick 3 distinguishes the 8-operation plain ring at tick 8. The search
ranks scheduled operations per tick among these three layouts. The count
doesn't measure execution time. Try periods 12 and 16 too. Other supported
even periods have no half-length fold in this grammar. With no cheaper
equivalent, the output keeps the ancestor and omits `morph.json`.

The child directory includes the chosen standalone `circuit.json`. Its
`morph.json`, when present, embeds both source artifacts and the transfer
tables. It starts on the parent. Send the JSON string `"swap"` to switch
either way between ticks. Send `null` to return to the parent at startup.
Neither control consumes a tick. The swap reads the current delayed values,
looks up their behavior class and installs a representative in the other
layout. Only the active circuit runs. The compiler builds replacements
before streaming begins.

### Compare your own scalar circuits

~~~powershell
python -m volumes compare parent8/circuit.json child8/circuit.json
python -m volumes morph parent8/circuit.json child8/circuit.json --out pair8.json
python -m volumes verify pair8.json
~~~

Use DrFrankenstein artifacts from grow or build --target drf. Both commands check the first case of each verified scalar artifact unless
you pass `--left-case NAME` and `--right-case NAME`. A mismatch reports a
shortest input trace and exits unsuccessfully. The compiler compares named
inputs and ordered outputs, including types. It tries every combination
of up to six flags by default. For scalar inputs, supply `--alphabet rows.json`
with a JSON array of 1 to 64 distinct complete rows. For example, a single
scalar port x can use `[{"x":0},{"x":1}]`. Only those rows can be streamed
through this pair. Restricting the alphabet changes the equivalence claim.

The analysis stops without a plan beyond 1,024 combined reachable states.
Verification rebuilds the tables and checks output and successor class in
both directions for every reachable state and allowed input. This covers
future observations through the selected ports. The target may have a
different internal history. Learned field boards and native libraries
remain outside this transfer path. [Research record](../log/2026-12-13/1914-drfrankenstein-swaps-a-running-genome-clock.md).

## Switch a pulse organ in a moving forager

Open the [live organ lab](../docs/volume/organ-lab.html). Patch 1 starts
before tick 10. Try both swaps there, then try patch 12. The animal's
growing motor cells keep running. Only the four-tick pulse memory changes.

Run `python -S -m volumes.organ_swap` with Node.js available to compare
the compiled organ with the original forager. Use `--offset 1` or
`--offset 3` to change when the swap happens, and `--out NEW_DIRECTORY`
to save the plan and traces. The default experiment uses 32 mirrored pairs,
each hungry and fed. [Evidence](../log/2026-12-13/1926-a-forager-swaps-its-pulse-organ-in-mid-stride.md).

## Grow a reader that turns

This Python experiment needs NumPy. Two senders X and Y repeat one pulse per
four ticks. A third sender is 10,000 times louder. Give them pulse positions
0, 2 and 1, then ask for X, Y, Y and X without restarting the clock.

~~~powershell
python -m volumes.check_genome_reader --word 0 2 1 --cues xyyx
python -m volumes.check_genome_reader --word 0 2 1 --cues xyyx --shift
~~~

Watch the last column change from 0 2 2 0 to 2 2 2 2 when the loud sender
moves one lattice step. Try changing its phase or setting `--gain 0`.
Each row shows the cue, the two sampling positions, the ring's complex
output and the decoded pulse position. A cue occupies four ticks and a read
takes four more. The fork returns home for each request.

Now reflect the distractor and compare the old mount to one developed from
three isolated flashes in the reflected scene. Choose a new output filename.

~~~powershell
python -m volumes.check_genome_reader --mirror --word 0 2 1
python -m volumes.check_genome_reader --mirror --build reflected.json
python -m volumes.check_genome_reader --mirror --reader reflected.json --word 0 2 1
~~~

The JSON records all 12 candidates, the winning gene, its reference phase and
the clock build. Omit `--mirror` when building for the original scene. Run
`python -m volumes.check_genome_reader` for the frozen fixture and add
`--reflect` for the paired regrowth test. [Experiment and limits](../log/2026-12-13/1751-growing-a-reader-that-turns-toward-a-question.md).

## Copy an entire population

[Open the dividing ear](../docs/volume/colonies.html). Drag it to rotate the view.
Pause and step from five cells to ten. Send two plus signs, then lower A to
zero and check what the seed hears. Changing copy spacing regrows the organ.

Use Node 22 from the root to replay the paired experiment. The checks use
the stored freezes in `volumes/results`. Give the search a fresh filename.

~~~powershell
node volumes/genome_colonies.cjs new-colonies.json
node volumes/check_genome_colonies.cjs
node volumes/colony_marks.cjs
~~~

[What can this genome encode?](GENOME_LANGUAGE.md) explains the four
gene groups, the two-sign task and the limits of the current readout.

## Predict a memory before replay

Try the optional [static distinction analysis](DISTINCTIONS.md) with NumPy and SymPy installed.

~~~powershell
python -m volumes predict volumes/examples/three_resting_states.json volumes/observers/three_observer.json
~~~

Change the observer's output from `signed` to `power` in a copy. The same three restoring states then give just two distinct final readings. No runner or case checks are invoked by this command.

## Watch a pulse travel

~~~powershell
python -m volumes build volumes/boards/relay.json --out relay.json
python -m volumes verify relay.json
'{"signal":0.625}','{"signal":0}','{"signal":0}','{"signal":0}' | python -m volumes run relay.json
~~~

Compare the [wiring](boards/relay.json) with what you see. All three ports start near 0.001 because these are learned cells with biases. Measured against an otherwise identical quiet run, the pulse changes the first output at tick 1, the second at tick 2 and the extra-delay branch at tick 3. The second relay reads the current first output. The third reads the previous first output. All three have their own activity.

The [shelf](SHELVES.md) checkpoint is relay_avg_s3, density 1. Its one input is a signed dip in local x. The writer projects (x, 0) onto the 16-point field ring. The one learned slice has 16 points and the reader returns only its x component. Each instance stores 32 binary64 activities. The build checks the ready flag, hold, job, lag and SHA-256 of the checkpoint against [the export](boards/relay.weights.json). These are separate one-slice cells with explicit joins. A continuous long relay strand would have different neighbourhoods.

## Change a connection

~~~powershell
python -m volumes build volumes/examples/latch.json --target drf --out latch.json
python -m volumes verify latch.json
'{"write":1,"reset":false,"extra":0}','{"write":0,"reset":false,"extra":0}' | python -m volumes run latch.json
~~~

The latch reports false at tick 0 and true at tick 1. In a copy of [latch.json](examples/latch.json), replace the entire value of the set input on the state node with the string `"pulse.out"`. Rebuild that copy. The compiler rejects the unexpected early write with `early_write: tick 0, port held: expected False, observed True`. The original checks make a timing change visible.

Scalar cases retain exact rational arithmetic and Boolean flags. Supply integers or rational strings for numbers. The scalar runner uses the first parameter case unless you pass `--case NAME`. Every input must be present on every line, including unused declared inputs. A line containing JSON null clears all state and history without producing a tick. The latch's reset port is an ordinary input on a tick.

## Build the five-cell fly

~~~powershell
python -m volumes build volumes/boards/fly.json --out fly.json
python -m volumes verify fly.json
~~~

The [fly](boards/fly.json) uses seed 1 at density 2. Each cell has 96 binary64 activities. Each named input and output is a pair [x, y] in the controller's arrow frame. The inputs in order are eye, flow, tilt, halt, height, vz, heading, yawRate. Outputs are lean, level, steady, climb, turn. Supply already scaled controller drives. The host provides sensors, body physics and motor commands.

## Produce a CPU library

Use a C++17 compiler on PATH. On Windows run these commands from Visual Studio x64 Developer PowerShell. On Linux and macOS the default compiler is c++ and CXX can select another executable.

~~~powershell
python -m volumes native relay.json --out relay-native
python -m volumes native fly.json --out fly-native
~~~

Each fresh directory receives a shared library, [C header](native/field_board.h) and manifest. Check that the command succeeded and the manifest exists before using the library. It records the binary hash, weight identity, ordered ports, component count, precision and measured batch-one replay error. Treat the library as a controller called by a host. It has no application entry point.

Call field_create with the batch size. Each field_step advances one tick using separate contiguous input and output double buffers shaped [batch, ports, components]. A relay has one component and a fly arrow has two. Serialize calls per handle, use field_reset between creatures and release with field_destroy. Single-kernel native schedules support current external inputs, earlier cells within this tick and previous-tick cells. Mixed boards use a separate delay ring. Changing the native source changes the backend identity. Rebuild and remeasure cached deployments before relying on old performance profiles.

## What verification covers

Version 1 JSON artifacts bundle the compiled schedule, ordered ports, delays and initial values, weights for trained cells, reference inputs and expected outputs. Verification needs no original descriptor or weights. A SHA-256 checksum covers the payload including port order. It detects accidental changes and supplies no authentication. Use trusted artifacts. Each field replay starts with zero activity and zero history, then repeats after resetting the same runner. The absolute tolerance is 1e-10 per component. The checks cover fixed inputs, not live animal behaviour.

The default references are [two 24-tick relay traces](boards/relay.replay.json) and [two 20-tick fly traces](boards/fly.replay.json). For different wiring, pass `--reference path.json` to build with an independently checked fixture matching the selected part. The fixture lists the part, then named cases with ordered inputs and outputs per tick. Use part for a homogeneous board and parts for a mixed board.

To regenerate the reference data separately, use new paths. The optional relay exporter needs NumPy and PyTorch. It evaluates a dense strip with the original sampled coefficients widened to binary64. The optional fly recorder uses Node and the shipped controller with both brake settings. It checks all 160 ticks per setting before saving excerpts. The lower-level field_board.py command writes the raw board format used by the existing JavaScript tools.

~~~powershell
python volumes/export_relay.py fresh-relay
python volumes/field_board.py volumes/boards/fly.json raw-fly.json
node volumes/bench/fly_replay.cjs raw-fly.json --fixture fresh-fly.json
python -S -m unittest volumes.test_artifacts
python -S volumes/check_engine.py
~~~

See [Wiring sentences](TENSOR_IR.md) for the nested tensor experiment.

## Compile two kernels into one library

The [mixed descriptor](boards/mixed.json) takes a signed signal and seven arrow inputs.
It drives a trained relay, embeds its output on the local x axis and uses the resulting
arrow in the five-adder fly. The relay output is also exposed as first.

~~~powershell
python -S -m volumes build volumes/boards/mixed.json --out mixed.json
python -S -m volumes verify mixed.json
python -S -m volumes native mixed.json --out mixed-native
python -S -m unittest volumes.test_mixed
~~~

Run the last two commands with a C++17 compiler available. Provide each tick to
the run command as a JSON object in the same format as a fixture input. A line
containing null resets all cells and delays.

The parts map selects one weight set each for shelf_relay and fly_field_adder.
Both must contribute to live outputs. Each instance has its own state. Modules,
fan-out and feedback reuse the volume compiler. Feedback requires at least one
delay. Mixed links allow 0 through 255 ticks of delay with zero initial values.
Use dip_x to produce (signal, 0) or dip_y for (0, signal). These are explicit
geometric embeddings with no added latency. Arrow-to-dip conversion is unsupported.

The native library embeds both sets of weights. The manifest lists their hashes,
port order and widths. Pass contiguous binary64 buffers to field_step. Within
each batch item concatenate ports in declaration order, storing each arrow as x
then y. The example consumes 15 doubles and produces 11 per item. One handle
retains separate state for each batch item. See [the C API](native/field_board.h).

The default [replay](boards/mixed.replay.json) pairs recorded relay readings
with the other seven drives from the first fly fixture, cycling those drives
over 24 ticks. The [reference generator](export_mixed.py) evaluates the fly
with a separate CPU PyTorch backend. For other wiring use --reference with
matching parts and independent expected outputs. An axis change can pass the
type checker and still fail the original replay.

## Any shelf strip part: the generic kernel

```
python -m volumes.strip list                       # which ready parts fit, and why the others do not
python -S -m volumes build volumes/boards/strip_relay.json --out strip_relay.json
python -S -m volumes verify strip_relay.json
python -S -m volumes native strip_relay.json --out strip_relay-native
```

A board selects a shelf part by id: `"part": {"kernel": "strip", "id": "sum_avg_s1", "density": 1}`.
Its operation is `strip`; each field slice is an input in slot order and the out slice is
the output. Chains (relay, body wave, invert) read and write the dip code (`dip64`); cells
read whole arrows (`arrow64`) and write a whole arrow unless the part declares a dip out code.
The weights come from `volumes/boards/strip/<id>.d<density>.weights.json`, exported from the
checkpoint by `python -m volumes.strip export <id>` (needs torch). Every build checks the
checkpoint's SHA-256 against the export and refuses a changed checkpoint. The artifact carries
two checks: the part alone against the school runtime that trained it (`part_replay`, from
library/density.py in float64) and the whole board on probe drives. 75 of the 103 ready parts
fit today, including field parts (library/fieldpart.py), which are resampled at the export
density: `python -m volumes.strip export fsum_L1H3_s1 --density 0.5`. A part with several out
slices (gear, leg, chains) gives its first out slice at its node; a **tap** node
`{"op": "<part>@<slice>", "inputs": ["<node>.out"]}` reads another out slice from the same state on
the same tick (or select one with `"out": <slice>`; [gear mirror pair](boards/strip_gear.json)).

**Assemblies**: several shelf parts in one strip, as `library/compose.py` builds a bug's chains and
clock ring. `volumes/assemblies/<name>.json` is `{"kind": "chain", "pieces": [[part, n], ...]}` or
`{"kind": "ring", "part": id, "n": n}`; `python -m volumes.strip export <name>` writes one export
pinned to every piece's checkpoint (`<id>@1x` is a field part baked at 1x, as the toys run it).
Every field slice is an input; joins are wired in the board with a tap one tick late
([bug B's cord](held/libbug_cord.json), [its clock](held/libbug_clock.json), both equal to
compose.Chain / compose.Ring to 1e-12 and kept in held/ until their parts pass the shelf door).
Rings of columns do not fit yet. [The fly board on the shelf adder](boards/strip_fly.json).
`shelf_relay` and `fly_field_adder` remain as aliases for the existing boards.

Several strip parts on one board: give each part a name under `parts` and use that name
as the node's `op` ([example](boards/strip_mixed.json): a relay, an inverter and an adder
compute a − b). Adapters `dip_x`/`dip_y` turn a dip into an arrow; names of adapters are reserved.

Geometry in the wiring (no weights): `x_of`, `y_of` (arrow to dip), `dip_x`, `dip_y`, `mirror_y`,
`scale` and `scale_dip` (times a constant), `scale_xy` (one constant per axis), `shift` and
`shift_dip` (plus a constant), `clip` and `clip_dip` (clamp to ±k), `pack` (two dips into one arrow),
`plus` (v + u, exact), `switch` (flag ≥ ½ picks the first arrow: a time switch from the body),
`times` (a·b) and `over` (a / max(b, k)): hand rules for scaffolds such as a carrier demodulator; `volumes/lower.py`
emits delays, moving means and the fish's demodulator from them,
`rotate` (turn v by the angle of u). Constants are literal values at the operation, for example
`{"op": "scale", "inputs": ["sum.out", {"value": "-37/100"}]}`, or module parameters
(`{"value": {"param": "eye_gain"}}`); there are no gain ports. [The fly brake as a board](boards/strip_glue.json); [the biped's Stand controller](boards/strip_stand.json).

## Input ranges

A frozen part only knows the input sizes its school showed it. `python -m volumes.ranges audit
<artifact or board> --traffic rows.jsonl` runs a board on recorded inputs (one JSON object per
tick, a blank line between episodes) and reports, per part node, the median and 95th percentile
of its largest input against the school's (`volumes/school_ranges.json`, sampled from the
schools' own generators by `python -m volumes.ranges measure`): `cold` (median below a third of
the school's), `hot` (above 1.5x its maximum) or `ok`. For parts whose job has an exact teacher
(the adders) it replays the part on that traffic at input scales 1/4 to 4 and proposes a scale
only where the error drops by a quarter and the largest recorded input, scaled, stays within the
school's maximum: two of the three shelf adders gain from a bigger scale
on the toddler's traffic, the third does not care ([log](../log/2026-12-13/0917-specialist-exchange-should-the-compiler-check.md)).
It never changes a board: a proposal is a flag for a blind live A/B, and the scale is a literal the
wiring's author writes in only after that test. Warning only.
`--draws N` also re-places each strip part N times at ½x to 3x and counts, per density, the draws on
which a bigger scale helps. A board ships one draw, so the plain audit speaks for that board; the
count speaks for the part. On the toddler the count ranked live recovery by adder and density far
better than the error itself ([log](../log/2026-12-13/0944-range-check-on-the-live-code-path-densities.md)).
