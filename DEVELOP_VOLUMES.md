# How to develop a new volume

Start by asking **what the part would do** with its existing dynamics and **what it can do** when its topology, inputs, or training change. Ask **what it should do** when you put it back into a larger circuit. Let the first two questions guide what you study, and use the third to test how the part serves its role.

Observe the part on its own. Change one connection, signal, or local rule at a time and measure what changes. A behavior that costs points in the full task can still expose evidence a local circuit could learn to use. For example, tentacle contact provides a way to study how a segment distinguishes pressure caused by its own motion from an external interruption. [Self-touch school plan](walk/PLAN_self_touch.md)

Once you can name a candidate computation, choose the simplest shape and wiring that could carry it out. Use a small test with an independently checkable answer. Then test whether training finds the behavior and whether it survives changes in size, density, and input.

## 1. Define the skill and the port

State the input, output, timing, and pass bar in one or two sentences. Include what should happen when the input goes quiet or changes late. Distinguish functions that should settle to the current input from memories that should retain evidence across a quiet period. Use the existing field ports and look for frozen shelf parts before designing a new one: `python lookup.py <operation>` lists the shelf jobs, datasheets and [lessons](LESSONS.md) that match. [School recipe](SCHOOLS.md) · [Shelf datasheets](PARTS.md) · [Port code](library/port.py)

Build an independent reference using arithmetic, a small simulation, or a hand-wired circuit. Where the intended computation splits into roles, verify each against its reference before joining them. Exact descriptors are a way to test state, timing, and routing before choosing a point-cloud realization. [Descriptor engine](volumes/README.md)

## 2. Choose shape and topology for the computation

Draw where the inputs enter, where state lives, and how information reaches the output. For each axis or added connection, name the job it serves. Start with one repeated local rule. Use a chain for ordered propagation, a loop for repeated circulation or retained state, a tree for branching or reduction, and a mirror or seam when the operation requires a sign or frame change. Treat these as candidates to test.

Keep track of **embedding** (where the points sit), **topology** (which points communicate), and **socket operations** (what changes as a signal crosses a boundary). Moving points in a proximity-wired cloud can change both embedding and topology. Preserve the graph when you want to test the embedding alone. Record input-to-output path lengths in ticks so you can tell whether a signal had time to reach the output.

## 3. Use controls that could overturn your choice

Pre-log the design, predicted outcomes, seeds, and pass criteria with `python log/new.py "Title"`. Compare the proposed layout with a simple baseline. If claiming an effect from geometry, test another embedding of the same graph. If claiming an effect from wiring, try a matched rewiring. Hold ports, point and connection budgets, training data, and settling budget comparable across arms. Report any differences that could explain the result.

Three results from the [extrapolation school](cog_orient/RESULTS.md) show how to read those controls.

- **A labeled axis needs a demonstrated job.** A time × derivative-order sheet did about as well as comparable cells on a line. Test whether adding an axis changes which signals can interact and what computation that makes possible.
- **Path length can explain a win.** Shuffling the sheet's wiring improved prediction and may have shortened routes to the readout within 20 settling steps. Measure how accuracy changes with time to settle.
- **Directional symmetry and magnitude transfer need separate tests.** Mirrored push-pull canals handled rotated gravity better in runs that trained, while three of six runs stalled. Learned volumes still struggled at stronger gravity. Hold out directions and magnitudes separately and count all starts.

## 4. Train one role and verify it after assembly

Train the smallest remaining part with density-averaged links. Keep the reference and already working parts frozen. Score the output through the standard port with its actual lag. Use at least three seeds per arm and include stalled runs. Check other densities with jitter, late input, unseen amplitudes, and any change in size or orientation the proposed topology should support. Then replace only that part in the original circuit and rerun its end-to-end checks. Record the density result in the part's metadata `density` block; `python library/density_status.py --check` fails without it. A part made of 16 fixed points loses some of them at ½×; school it as a field part (`FIELD=1`) when ½× matters. [Training and shelf checklist](SCHOOLS.md#the-recipe)

Keep raw outcomes under unique filenames and record how to reproduce them in the [lab notebook](LOG.md). Report how many starts passed, the range of errors and settling times, and the conditions where transfer failed. Follow the [project handoff](CLAUDE.md) for shelf, journal, and toy updates.

## Worked starting point

Run `python volumes/check_engine.py` from the checkout root to verify the exact engine. In the [streamed curve-fitting bench](volumes/README.md#streamed-curve-fitting), you can inspect basis construction, product trace retention, and coefficient readout independently. The proposed first exercise replaces one product trace while the other traces and solver stay exact. Compare a compact recurrent layout with a simple control using the same port, then check whether the assembled circuit still fits lines and quadratics. The proposed port geometry is recorded in the [curve-fitting port notes](volumes/README.md#shape-and-topology-for-the-trained-port).

For paired parts with opposite physical effects, trace the orientation through each socket and test composition of the joins. The [mirror-seam method](SCHOOLS.md#testing-a-mirror-seam) gives a matched control and a whole-body swap test.
