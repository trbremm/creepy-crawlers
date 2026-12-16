# DrFrankenstein brain builder

Use Python 3.10+ and Node (tested with Python 3.13 and Node 22). Extract the ZIP and open PowerShell in DrFrankenstein, the folder containing volumes and brains. In the lab checkout use the repository root. No pip or npm install is required. The kit contains source, frozen data and 12 compiled examples. It has no hardware connection.

## Make the hive put the brakes on

~~~powershell
python -m volumes catalog
python -m volumes make hive_brake --out my.json
python -m volumes verify my.json
$six = '{"center":0,"neighbors":6,"x_m":1}'
$quiet = '{"center":0,"neighbors":0,"x_m":1}'
(@($six) + @($quiet)*8 + @('null',$quiet)) | python -m volumes run my.json
~~~

The cell is empty with six occupied neighbours. Seed 29's HighLife answer parks the robot at tick 0. On tick 1 the brake releases, but the next stroke waits until tick 8. Watch drive_mps change from "0" to "18/25". A null row resets both parts without consuming a tick. The last quiet row gets an immediate stroke. Exact scalars travel as integers or quoted fractions on input and strings on output.

Copy volumes/recipes/hive_brake.json to life.json and change highlife_29 to life_29. Try python -m volumes make life.json --out life-brain.json. The old tick 0 check should fail. Predict the new answer, then change the first two expected values to false and "18/25" and rebuild. Feed the same rows. With three neighbours both readers park. Both seed 11 cell readers are silent on every address and remain available as failure controls.

Try python -m volumes make coincidence --out pair.json and send {"cut":false} for 49 ticks. The two folded clocks flash together at 0, 24 and 48. Open the fast clock only on tick 3 to lose the later coincidences.

## Build and inspect

The v2 listening clock keeps the pulse on its original cell through a fold. If that cell was the detector, its predecessor becomes the next detector. Run `node sphero/check_clock_alignment.mjs brains/listening.json` in the extracted kit to test 48 simulated histories. The old v1 board requires the old kit because it pins the clock source.

~~~powershell
python -m volumes make mixed --out trained.json
python -m volumes make volumes/examples/relay.diagram --out drawing.json
python -m volumes make listening --out ears.json
'{"x_m":1,"beat":true}' | python -m volumes run ears.json
python -m volumes robot
python -m volumes.shelves --shelf motion --status ready
node volumes/check_bodies.cjs
python -m unittest volumes.test_builder
python -m volumes pack --out DrFrankenstein.zip
~~~

Choose fresh output names. To skip compilation in the kit, use brains/mixed.json or any other brains/<recipe>.json directly. For a CPU library use python -m volumes native trained.json --out native-mixed in an x64 Visual Studio developer shell or with C++17. The original build, robot, grow, evolve, compare, morph, verify and run commands remain available. Try python -m volumes --help.

## Architecture and project boundaries

1. **Find a source.** Catalog lists named recipes, robot genes, body ports and allowed imports. The checkpoint shelf indexes 333 local metadata and weight pairs at packaging time. Ready, experimental and held are school judgements. Only a part with a dedicated adapter can execute. No automatic loading of arbitrary checkpoint code.
2. **Link.** make accepts a recipe name, JSON path or .diagram drawing. Use the existing version 1 scalar descriptor plus an imports object keyed by local module name. Each value has a source string. The linker gives child modules private names, checks collisions and expands each use into its own state. The original compiler checks scalar/flag types, same-tick cycles and delays, then prunes unused work. Imported fixtures have their own tests. Supply cases for the new board. Its checks are the evidence for the join.
3. **Choose a runtime.** Exact modules use the scalar schedule. Field and mixed boards keep their own vector kernels, replay tolerances and weight identities. Listening needs Node and the kit's pinned JS at runtime. Hive conversion needs Node at build time only. Its scalar artifact embeds decisions enumerated from the frozen networks. This preserves a finite readout, with no neural dynamics at runtime. It cannot certify learning or generalization.
4. **Verify and distribute locally.** pack collects explicit compiler sources, runtime files, shelf data, compiled examples and SHA-256 digests. It extracts to a temporary directory, ignores Python environment variables and site packages, reruns the tests and compares rebuilt brain hashes before copying the ZIP. The manifest detects accidental changes. It provides no publisher authentication. Keep the whole folder for listening.

| Source family | What works | Boundary or next adapter |
| --- | --- | --- |
| Memory, reflexes, ribbon and volumetric networks | latch, reflex, reflex_history_buffer, insulation. Import by name. | The original experiments and training environments stay in the lab. |
| Geometry, genomes, relations and moire experiments | Import flash every 8 ticks with optional variant auto, signed, plain or toggle. Import relation/X or relation/I, Z or H with the same prefix. coincidence tests multiplication of two pulse trains. | Temporal coincidence borrows a principle from the older grating work. It does not simulate spatial sheets. |
| Colony, CA, hive and Turing machine | Import hive/life_29, hive/highlife_29, hive/counter_29 or hive/alternate_29. Seeds 11, 29 and 47. | Cell inputs center 0..1 and neighbors 0..8 give alive. Tape inputs state and symbol 0..2 give write, direction (left/stay/right = 0/1/2), next_state. Invalid addresses give -1 on every output. The host supplies the grid or tape. |
| Fly and library | relay, fly, mixed and two drawings. Mixed connects trained dip and arrow ports via dip_x. | Keep these as whole boards. The scalar linker rejects vector imports. |
| Sphero and Frankenbolt | Import frankenbolt or bolt_direct. listening is a standalone live-organ genome. | The robot compiler checks physical units inside each genome. At a scalar import boundary the caller owns scaling, coordinate frame and cadence. Use arena metres and 200 ms ticks for frankenbolt. The genome and brake are designed scaffolding. |
| Growing bodies and Moire Cells | The kit runs the lab's own five bud-based body simulations with ordered profiles and contact cuts. | Separate Node runner. The sibling dish's continuous regulators and inherited cell state need a time and reset contract before joining. No external checkout required. |
| Vision, antennae, bug, spider, walk, tentacle, water, hopper, pillbug, biped, Mote, energy, decide and neurons | Use the shelf to locate related senses, drives, movement and selection candidates. | Each still needs its own body frame, state, sample rate and actuator replay. No universal animal loader. |
| Arithmetic, cognition, memory schools, swarm, tissue, rings and fractal | Existing lab evidence guides part selection and comparisons. | Require a frozen callable export and a measured port before admission. |
| Agent, language and transformer shelves, grammar, rationality, democracy, Descartes, Darwin and Mendel | Research references for choosing, composing and comparing parts. | Text workflows, trainers and search processes stay outside the tick loop. |

To add a new scalar part, start with a local module in a copy of the brake recipe. Give it explicit inputs, outputs, delays and paired cases where changing only its connection changes an output. For a new external family, add a source adapter in volumes/builder.py, name its runtime assets in volumes/kit.py and add a consumer test in volumes/test_builder.py. Keep a failing seed. A replay match measures fidelity to a source, even when that source is wrong.

