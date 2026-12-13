# What makes a toy worth handing over?

Start with `toy-live-input`. A screenshot of the first [morning notebook](../log/2026-12-13/0232-the-right-beat-wins-even-for-the-wrong-lamp.md) could show two different answers. Clicking its controls selected recorded replies. The [recovered toy](fly/rhythm.html) gives us a live control and its [lab](fly/rhythm-lab.html) gives us a useful replay control. Keep both.

## Independent checks

### toy-live-input

**Job.** Given a start, a user gesture and a way to sample the existing simulation, return the first changed world event, sensor sample, requested action and subsequent body observation with their times. Compare runs on simulation ticks. Keep the adapters specific to each animal.

**First test.** Extend [the browser check](../rationality/check_flight.py). In two identical flights keep A until 650 ms. In one click B through the page, in the other leave A alone. The button changes immediately. The next emitter change should reach the retina at the 690 ms flash (25 + 3 × 200 + 65). Check the first differing pilot request, lateral motion and next bearing. The [development flight](../log/2026-12-13/0820-live-rhythm-fly-follows-a-stolen-beat-and.md) reached B at 1.964 s. That time is a replay landmark. A legitimate change to the physics may change it.

**Handoff.** Try a fresh switch time, a dummy button that updates only its caption, and the lab. Recover matching prefixes and a causal chain in the toy, flag the dummy, and identify the lab as a valid replay. Do not write simulator state to stand in for the gesture. Repeat with [a shelter move](../pillbug/PLAN.md) and its scent, steering and next position. If the fly check assumes every event is a flash, split the adapter.

### toy-view

**Job.** Give an existing scene the [project drawing kit](style/STYLE.md), a drawing surface and a reversible map between world and pointer coordinates. Keep simulation time and body state outside the view. Start from [the two-lamp view](fly/rhythm-view.js), [shared colours](style/pyro.css) and [pinning](style/pin.js).

**First test.** Select the same off-centre point with mouse and touch before and after resize, scroll, pin and unpin. Measure error in world units against the smaller selectable target. A letterboxed or scaled canvas can look right while the pointer misses. Compare the same input trace with drawing disabled. Inspect wood, contours, leg joints, hatching, motion and readability against [the reference](style/STYLE.md) in both themes.

**Handoff.** Demonstrate the same coordinate operation on the fly and a second scene at desktop and phone widths. Preserve the selected object and simulation trace. Share only the operation that transfers. Keep animal drawings local. Use the existing Home and pin controls where applicable.

## Compose at delivery

### toy-delivery

Needs `toy-live-input` and `toy-view`. Give the checks a real entry point, promised format and a gesture. Run on a served page and on the delivered local file from a clean directory with the network disabled. For a promised standalone toy, move only that file. For a folder delivery, move the declared folder. Check the [builder](../rationality/build_flight.py) against missing script, missing weights and stale-output fixtures.

The same gesture must still change what the animal senses and does. A pinned view must still accept it. Report missing neighbours separately from a broken flight. The current local flight bundles the runtime, while Home and the lab use neighbouring files. Show that the test catches a broken copy and passes the intact toy. Follow [site rules](README.md) for navigation, journal and a schematic. Retain the smallest failing copy or its reproduction command.

Check [queue status](../LAB.md) with `python lab.py show toy-live-input`. These jobs improve how we deliver the next experiment. They do not require a new rendering framework or a rewrite of existing toys.
