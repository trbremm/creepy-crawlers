# Living material across the toy bench

[Play the newest 19](../docs/journal/index.html#material-4) · [Read-head and support experiments](../log/2026-12-16/0000-standalone-material-toys.md)

90 pages now use the material. This batch includes seven live experiments, two interactive illustrations and ten independent receivers. Several pages share a mechanism. Run `python -m hyper_shelf.check_pages --serve` and open [the journal](http://127.0.0.1:8765/journal/index.html#material-4). The tentacle archive uses local MuJoCo assets over HTTP.

The 17 editions in `docs/material-local` include their archived scripts and data. Rebuild them with `python -m hyper_shelf.standalone` in the original workspace with the local spawn experiments, agent shelf and biped results available. The schools and vivarium drawings are edited directly. Test all 19 with `python -X utf8 -m hyper_shelf.check_standalone`.

## Previous 71 pages

[Play the previous 23](../docs/journal/index.html#material-3) · [Receiver experiments](../log/2026-12-16/0000-material-receivers.md)

The 71 pages include 20 new receivers and three new integrations in running simulations. Run `python -m hyper_shelf.check_pages --serve` from the project root and visit [the local collection](http://127.0.0.1:8765/journal/#material-3) for all pages. Several fetch local JSON or import browser modules and need HTTP.

- **Capsule** solves unilateral contact around two changing rest shears. Full bend is scaled to 2 mm at the tip. Try 15 mm on X, hold, release, wait and clear.
- **Sphero twin** samples a 13 × 8 sheet at 20 ms intervals. Bilinear load at the contact changes rolling drag. Each calibration and trial starts fresh. This changes simulator exports. Imported hardware traces bypass the sheet.
- **Painted cave** stores the light in a 17 × 9 sheet and shades the cave with its afterglow. The moth still uses the original steering illustration.
- **Live receivers** sample the displayed data on demand. They never steer a recorded animal. Each Load holds one sample for 12 updates. Wait supplies 40 zero loads. Reverse applies a quarter-strength load opposite each nonzero channel for one update. Clearing releases the receiver while keeping the sample signs for another pulse. A change of geometry or channel count starts a fresh receiver.

Receiver loads clip to the interval from −1 to 1. The slice, lattice, pass and router views supply spatial coordinates. The pressure strip and signed rails use linear layouts. Other receivers use a designed ring in channel order. The receiver on the note page accepts only editable arithmetic inputs. The tip on each toy describes the values being sampled.

Run `python -X utf8 -m hyper_shelf.check_receivers` to exercise this batch with Chrome and Playwright.

## Previous 48 pages

[Play the previous 25 toys](../docs/journal/index.html#material-2) · [Measurements and limitations](../log/2026-12-16/0000-more-live-material-toys.md)

Together with [Memory](../docs/memory/index.html), [Density](../docs/density/index.html) and the earlier 21 below, this earlier batch covered 48 pages. All 25 new pages ran directly from disk. Each tip identifies the affected part.

| Pages | What the material changes |
|---|---|
| Brain garden, wiring lab | Four individual listeners and hidden banks for the wired skills. Mirrored halves have separate banks. |
| Bodies, Habitats, Inheritance | Feedback at the grown sites using scaled body coordinates |
| Tide, Feeding | Restoring force on twelve skin patches per swimmer |
| Organ, Development, Lifecycle | Individual host cells, growing receptors, or two scent samples during a single passage |
| Colonies, Couriers, Reread | 32 ear sites across bursts, muscle recoil, or two four-point scent patches during the displayed chase |
| Moiré, Fringe Life, Rings | Sibling gates, an 8 × 8 cell patch per site, or two interpolated 13 × 13 sheets |
| Windows, Genome | Light passing flexible shutters, or a downstream detector measuring the exact pulse train |
| Tuning, Motion, Loops | Fresh six-tick receivers or a simulated tabletop. Phone and imported samples bypass the tabletop. |
| Shadow, Molt | Extra damping in individual springs during live play. New bonds get fresh histories. |
| Frankenbolt, Compiled twin | Contact changes rolling drag on a 29-point track. The clock and command interpreters stay intact. |

Geometry, gains and detector threshold are experimental choices. Material updates use the existing two 10 ms substeps. A toy event can represent one update, several ticks or an entire trial. A cleared material cannot undo earlier movement or change a trace already computed. Some loads stay below the plastic threshold.

## Earlier 21 toys

[Open the journal](../docs/journal/index.html#material). In the socket, draw a loop and retrace it. Try again after **Clear dents**. In Critters, pick the Library or Seeing bug. In Tentacle, offer the fish and watch the swimming clock.

Twenty pages open directly from disk. For Tentacle's modules and WebAssembly, run `python -m hyper_shelf.check_pages --serve` from the repository root and visit [the local journal](http://127.0.0.1:8765/journal/#material).

## What moves

| Pages | Where material acts |
|---|---|
| Arena, Terrain, Vivarium, Bend, Water, Critters, Tentacle | Seven slices of the trained movement clocks. In Tentacle only the fish gets this change. |
| Calib, Decide, Fly | Trained eyes, with independent histories for the two sides |
| Flight rhythm | Five adders in the flight board |
| Spider, Catalog | Spider's seer and keeper, Catalog's pair of angle cells |
| Habit, Neurons | Touch and choice columns |
| TM, Seams, Branch | Four recurrent channels per slice, the interactive carry, and the branch experiment's hidden responses respectively |
| Socket, Frankenbolt ear, Pillbug | A designed pressure lining, the simulated listening channels, and the simulated shell and drive |

The [browser adapter](../docs/style/hyper-bench.js) keys each history by its running state. The [geometry exporter](toy_places.py) draws eye and adder positions from checkpoints. The socket and pillbug use designed rings. The branch experiment uses hidden unit order. These placements are experimental assumptions.

**Bend** shows current deformation and **dent** shows the shift in resting position. The meter averages absolute values across active points and updates in each sampling window. A brief response may round to zero. Clear dents discards both deformations and pending material signals. Neural activity, learned weights and the scene survive. Trigger another input on event-driven pages. Clearing during play cannot recreate the original starting conditions.

## What held up

In 3,000 isolated steps, a gain of 0.05 stopped one walking clock. At 0.005 both kept cycling. The simulated ear heard “again” with a changed score, and still misheard a different input. These probes test feedback and continuity. They establish no improvement in learning, memory or navigation. Frozen checks and physical robot controls remain separate.

[Prediction and results](../log/2026-12-16/1054-living-material-across-the-toy-bench.md)

Run from the root with Node, Python, Playwright and Chrome.

~~~powershell
python -m unittest hyper_shelf.test_shelf hyper_shelf.test_toys volumes.test_shelves
node hyper_shelf/toy_controls.cjs
python -X utf8 -m hyper_shelf.check_more
python -X utf8 -m hyper_shelf.check_pages
python -X utf8 sphero/check_listening_page.py
python -X utf8 rationality/check_flight.py
python -X utf8 agent_shelf/information/check_volume_reader.py
python -X utf8 pillbug/check-implant.py
~~~
