# Godot compiler milestone

Compile the existing typed flight board into a drop-in Godot 4 script. The board compiler owns type checks, alias resolution and the tick schedule. The Godot backend emits the schedule and embeds the frozen coefficients. Godot owns body state and clocks the controller.

## Acceptance

- Fixed-input replay. On both existing 160-tick browser traces, every component of all five arrows must agree within 1e-10 at startup and after reset. Interleave a second instance to check that its history and recurrent state are independent.
- Live engine test. A simple planar body should close to within 25 pixels of a target initially 150 pixels away on either side, within 3 simulated seconds. Disable the board's motor outputs in a matched run. The body should stay at the start. Movement must feed back into the next target and velocity measurements.
- Assembly check. Change the delay on one board connection and require the original fixed-input replay to fail. If replay passes but the body misses, inspect host units, signs and gains before changing the learned part.

The first live adapter supplies ideal target displacement and velocity, planar dynamics, and the conversion from arrows to acceleration. These are scaffolds behind the named input and output ports. Flight-model equivalence requires the original sensory and wing dynamics or replacements tested against matched live worlds.


## Build and run

From the repository root, with Python and Godot 4 on the command path:

```powershell
python -m volumes build volumes/boards/fly.json --target godot --out volumes/godot/demo/flight_board.gd
godot --path volumes/godot/demo
```

On Windows, use the Godot console executable for the commands below. Click inside the arena to move the fruit. Press Esc to reset. The build command requires a fresh output path.

To embed the emitted script in a project, preload it and call `new()` once per creature. Call `step(inputs)` once per controller tick. Supply each named input as a two-element numeric array or a `PackedFloat64Array`. The output dictionary contains the named arrows. The generated script declares the ordered ports, seed, density, and hash of the compiled board. `reset()` clears history and cell state. A missing or malformed input reports the port and leaves the tick unchanged.

The executable demo uses 1 ms controller and body steps inside the Godot physics callback. Positions are in pixels. The two measured target displacements and signed velocity terms supply the inputs used by the planar body. The unused tilt, haltere, heading, and yaw-rate inputs are zero. The same compiled script provides all five outputs. The demo reads the horizontal component of `steady` and the first component of `climb` as its two acceleration commands.

## Reproduce the checks

The existing Node.js runner captures the reference inputs and answers from the original browser fly. Use fresh scratch paths for both files.

```powershell
python -m volumes.field_board volumes/boards/fly.json board.json
node volumes/bench/fly_replay.cjs board.json replay.json
godot --headless --path volumes/godot/demo --script res://verify.gd -- (Resolve-Path replay.json)
```

The verifier exits nonzero on an output mismatch and identifies the case, pass, tick, port, and component. For the assembly check, save a copy of the fly descriptor with the delay from `lean.out` to `level` set to zero. Build that copy into a duplicate of the demo project and run the same verifier against the unchanged replay.

Godot 4.6 on this Windows machine matched all 3,200 replay components exactly. Final live target errors were 3.36 px and 3.58 px. Both neutral controls stayed 150 px away. The zero-delay variant failed on `level[0]` at tick 1. Emitting only sums consumed by recurrent cells and specializing them in source reduced headless callback p99 from 118.6 ms to 16.5 ms on the two live routes. That timing includes board execution and the arena's headless update. Rendering and crowd performance remain unmeasured.

## Next decision

Run the original flight body through the Godot boundary on matched worlds. Compare its sensor and motor traces before scoring catches. If board parity holds while body behavior diverges, fix the host adapter. Measure the complete frame on one fly and then a crowd before choosing between GDScript and the existing native runner. Once a second body needs the same interface, test frame and mirror declarations against straight, one-seam, two-seam, and side-swap fixtures.

## Export to Web

Use Godot 4.6 stable and its matching export templates from the [Godot release archive](https://godotengine.org/download/archive/4.6-stable/). Build the controller as above, then run this from the repository root in PowerShell.

```powershell
godot --headless --path volumes/godot/demo --export-release Web (Join-Path (Get-Location) 'docs/godot-fly/game.html')
python -m http.server --bind 127.0.0.1 --directory docs 8000
```

Open `http://127.0.0.1:8000/godot-fly/`. The `Web` preset exports the arena and generated controller as a single-threaded release. Keep all generated `game.*` files together. The checked-in `index.html` embeds the generated `game.html`; GitHub Pages serves the same files from `docs/`. The browser limits catch-up to one physics callback per displayed frame, so playback can run slower than wall-clock time on a busy device while controller steps remain 1 ms simulated time.
