# What can the genome say?

[Five little nervous systems](../docs/volume/bodies.html) connects the [body ports](BODY_PORTS.md) to the bud engine. Each designed genome grows a strip of sensing and motor cells before the first movement.

[Turn the 3D ear](../docs/volume/colonies.html) · [Frozen test report](../log/2026-12-13/1905-can-a-developing-volume-copy-itself-and-divide.md) · [Source](genome_colonies.cjs)

A useful distinction is **what survives copying**. The cells of a child volume inherit the parent's arrangement and internal links. That gives the child a starting computation. It does not tell another volume how to interpret the result. In lineage 29, sampling the same seed one tick later changes the question it answers.

## There are several languages here

- [Relation trees](RELATIONS.md) give robot flag ports a composable gene. A child can be grafted by occurrence. The compiled boundary alone cannot answer later interior edits.

- [Robot genomes](robots/README.md) name a body, reusable parts, wiring and replay checks. The scalar schedule can receive flags from a [refolding pulse ring and a growing knock ear](robots/README.md#grow-the-listening-frankenbolt) through a linked Node runtime.

- [Pulse development](genome.py) grows and folds lattice rings. It searches over bends and closure sign. Its [scalar backend](engine.py) also knows exact rational arithmetic, flags, selection, clipping, thresholding, latches and delayed links. Having a backend instruction does not make it a heritable growth rule.
- [Buds](genome_buds.cjs) express resource competition, local division, rotation, contact formation and death. The [movement](genome_capacity.cjs) and [hunger](genome_hunger.cjs) experiments attach observation and action through a supplied interface.
- [Democracy](../democracy/GENOME.md) adds an optional `council` locus to buds. Cells accumulate their energy deficit, receive neighboring claims and pass a bid up the living family tree. The fraction of supply awarded to the winner can mutate. Existing genomes retain their proportional allocation.
- [Colonies](genome_colonies.cjs) add 3D growth, whole-group replication and inherited phase modulation. This is a separate experimental interpreter. Its genomes cannot yet run as compiler artifacts, import a learned shelf part or plug themselves into the hungry creature. Its fixed construction budget replaces the older living metabolism.

## Read a colony genome

Open [the frozen JSON](results/genome_colonies.json) and look at the copy-enabled entry for seed 29. The four gene groups parameterize a fixed schedule. They are not an arbitrary sequence of instructions.

| Gene | Inherited operation | What the developer supplies |
|---|---|---|
| `bud` | Select a parent by local phase, age and previous offspring. Place a new point by stride, yaw and pitch. Inherit phase with a sibling-dependent increment. | A competition over the current population at each growth step. Points stay where they were born. |
| `copy` | At maturity, translate all current cells. Remap local links. Carry age, number of offspring and phase. Offset the daughter's regulatory phase and future growth orientation. | External connections are made afresh. Splitting the remaining 32-cell allowance and reserving room for more growth forces four groups of eight over the tested maturity range. No ongoing firing history is copied. |
| `dock` | Form directed contacts by distance and affinity. A phase difference sets the delay, and a phase sum sets signed strength. | Local testing of both directions at each birth, one to three ticks of delay, no privileged link for ancestry. |
| `fire` | Sense the scalar field and combine delayed signals with a retained fraction of the last response. Phase controls sensitivity and retention. | Average incoming contributions, saturate with tanh, start from rest. The outside reader can watch only the seed. |

The full organism is scored for preserving both independent signs. No cell receives an A or B label. Source positions, local field shape, observation interval, readout family, target answers and selection rule are supplied. Evolution finds the layout, contact choices, signed mixing and delays within that family. The read ticks and polarities are fitted outside the network. The owner can move a source or change copy spacing in the toy and see when the convention fails.

## Operator inventory

The right column names a test that would justify a stronger claim. A mechanism available in a different project experiment is listed separately from evidence that the colonies used it.

| Operation and nearby evidence | What the growing language currently covers | Missing distinction or next test |
|---|---|---|
| Duplication, translation and differentiation | All nine copy events passed independent checks on the translation, developmental state and remapped internal links. All twelve final groups span three dimensions. | A copy of a working memory would also have to specify which delayed samples, traces and clock phase survive. Compare a warm clone with a reset clone on a common continuation. |
| [Half-turn seams, twists and negated twins](../PARTS.md#operations-applied-to-a-part-no-retraining) | Line 29 chose a phase change of π. On corresponding cloned cells it negates sensory gain and retention. Two applications restore both. This is a coefficient identity. | It does not imply a logical NOT on a complete volume. Test the same input on straight, single and double joins with the physical sides exchanged. |
| [Addition, subtraction, multiplication and routing](../ROADMAP.md) | Signed weighted sums and scaling by inherited constants are native. Nonlinearity allows interaction. The aggregate divides by the original input count even in a lesion. | No exact variable-by-variable product or address-controlled mux in this rule. Swap a pointer at fixed data, then change just the selected value. |
| [Phase, reflection and a single wire](observer_computation.py) · [One-way taps](one_way_read.py) | Signs can share the seed at different ticks. For line 11 an unordered record cannot recover all words. For line 29 it can. | The observation clock is external. Shift the onset without moving the reader, or erase time zero and test the remaining rotation classes. |
| [Signals sharing time](exchange_time.py) · [Moving waves](relational_wave_memory.py) | Multiple delayed paths meet at one cell. The sign of a delayed mixture carries distinguishable messages. | There is no guaranteed orthogonal basis or conserved signal norm. Hold one sign fixed, vary the other, and compare the raw responses before thresholding. |
| [Ring closure and latches](../PARTS.md#operations-applied-to-a-part-no-retraining) · [Memory classes](genome_memory.py) | Recurrence and finite delay can hold a transient. A 12-tick response after a flash demonstrates a short history. | It gives no persistence guarantee. Require write, quiet, read, overwrite and reset on a live state. Compare paired histories by a distinguishing future input. |
| [Moiré intersections](moire_intersection.py) · [Seam clocks](seam_dialogue.cjs) | Loops of unequal latency are possible. Mixed delays mattered to the frozen readers. | No autonomous period bank, phase reset or coincidence detector has been established. Withhold an expected pulse and test the next predicted coincidence. |
| [Spatial address and active listening](genome_reader.py) · [Turn and tune](genome_turn_tune.py) | Birth locations and phase gates provide static selectivity. Developmental reorientation changes the next site. | The mature colony cannot turn to sample again. Give it a movement port, clamp the resulting pose and check what becomes newly observable. |
| [Density, ports and calibration](../PARTS.md#standards-interfaces) | Averaging is present. The decoder fixes two signs and times for a single frozen build. | No transfer across densities or arbitrary pairings. Exchange daughters between genomes without recalibrating. A sign, gain or tick mismatch is a failed join. |
| [Adaptive links and habituation](../neurons/plastic.py) · [Growth and energy](genome_buds.cjs) | Selection changes inherited parameters. The colony's adult weights do not update. | Test same-individual recalibration after an input moves. A new search cannot count as learning during life. |
| [Tape and head](../docs/tm/) · [Hierarchical composition](../ROADMAP.md) | Whole-group replication reuses local structure recursively once in these trials. | No named, movable head, writable address space or unlimited recursion. Test two equal-mean tapes with opposite selected values before extending the tape. |
| [Distinctions and geometry](distinction_space.py) · [Shared causes](causal_universe.py) | A known Euclidean space and local contact law support counterfactual message replacements. | These experiments assume three dimensions. They cannot infer them from causal relations. Distinguish shared ancestry from duplicated information using independent bit flips. |
| [Information-guided pruning](README.md#information-guided-pruning) · [Finite-state verification](memory_classes.py) | Lesions, activation replacement, symbol collisions and empirical mutual information are external instruments. | A useful operator need not be a neuron instruction. Keep the tests outside, declare legal inputs, precision and interventions, and compare intact and edited behavior on fresh continuations. |

## A specific limit we can prove

Let the two input signs be A and B. Reverse both. In this experiment every local initial field reverses. Each following step consists of fixed signed weights, delay, addition and an odd activation. By induction the entire trace changes sign. The frozen sign reader shares this property. The [response check](colony_marks.cjs) measured zero inversion residual in every tested pair.

Agreement has the opposite symmetry. Both ++ and −− mean agreement. **No single signed sample with fixed polarity in this grammar can report agreement as +1 and disagreement as −1 for all four pairs.** The trace can still contain both bits. For instance the outside reader of line 29 can multiply the two recovered signs and recover agreement on all 512 test cases. The obstruction is at the chosen response port, not a shortage of stored distinctions. It does not apply to a general nonlinear observer, a biased cell or a different input encoding.

The smallest next experiment is to let a gene choose one additional local response, the square of a signed mixture. Compare it with the unchanged rule on agreement, scoring one signed answer after a suitable threshold on magnitude. Run the same task while independently varying both gains. A large magnitude can also come from one loud source. If that ambiguity wins, test a product of two separately delayed inputs before adding more cells.

## A program that lives for one response (#76)

[Splice a message](../docs/volume/colonies.html) · [Interpreter](genome_transcripts.cjs) · [Replay](results/transcript_checks.json)

The ear stores more distinctions than one signed answer can express. Try the same two flashes, A positive and B negative. Read tick 11 and the reply is positive. Keep tick 10 as well and the product is negative. The activity strip stays identical. The ear has answered a different question about the same event.

The computational analogy has three lifetimes.

1. **Genome.** Beside the fixed growth instructions, a shared list describes possible readers. In line 29 it is `+t11 +t10 multiply negate emit`. Selection chose the signed times and combining operation. We supplied the available operations and splice patterns.
2. **Messenger.** A mask keeps instructions in order. The simulator sends them along directed contacts from a copy to cell zero on a separate digital channel. The address, path search, channel and cue are supplied. The neural signal itself carries neither instructions nor task labels.
3. **Local state.** Translation creates sample slots and an operation for one twelve-tick frame. Expiry clears even an unfinished pair. The cell needs no access to the original flashes or the writer's cue.

This tests the product proposed above directly. Multiplication changes the symmetry of the response. Splicing changes which computation runs. The message determines where and when it is available. These are separable jobs. On two known tasks a one-bit choice between installed readers gave every same answer at lower payload cost. A third splice could reuse the second reading with a sign flip without fitting again. An installed reader with the same options could do that too.

The next boundary is who chooses the splice. Give a writer a local cue and reward only a downstream consequence. Swap the cue between copies while holding the flashes fixed, then interrupt the messenger while leaving neural activity intact. This would test whether the population can control the environment that interprets its own signals.

## Who requests a replacement? (#83)

In the [forager lab](../docs/volume/organ-lab.html) you choose when to swap.
The [development experiment](../log/2026-12-13/1937-can-a-bud-genome-request-its-own-organ-change.md)
gives the bud genome a `replacement` field. It supplies polarity and a
threshold, optionally applied to a change across one tick. The founder
reads the mean of its existing incoming messages. Its first crossing
requests a change. The cell has no access to the launch bit or body clock.

The host binds the request to the pulse organ. The compiler checks the
two possible layouts and transfers the memory needed for future output.
The offspring recipe carries the rule. Each run starts with a fresh
detector and organ. The compiler's state map and the two implementations
are supplied by the experiment. No colony interpreter or messenger is
required for this one destination.

Run `python -S -m volumes.check_organ_gene --wiring` with Node.js for the
one development example. A pulse begins at 13 and the founder requests a
swap at 16. The replacement emits the last high tick. The frozen rule
missed all 43 bursts on new worlds. Scoring one-tick changes favored
silence. This is a working connection with an unreliable trigger.
The next question is whether an individual incoming contact retains
evidence that averaging loses. Keep the motor's own inputs fixed while
changing only which contact the regulator observes.

## Grow a second nose (#86)

[Live development lab](../docs/volume/development-lab.html) · [Frozen genomes](results/development_freeze.json) · [Results and controls](../log/2026-12-13/1944-growing-a-second-nose-while-the-first-one-feeds.md)

The juvenile samples one flavor at birth and uses it to accept food.
Its replacement grows a central cell and two buds beside it. Once the second
bud arrives, the new organ can take over, preserving the taste and gaining
lateral steering. The compiler checks the taste register on its own. It
allows the same future taste reads and writes in either encoding. The
steering port is new and is tested by letting the animal move.

All founders start with three switches off. Mutations can turn on growth,
control at maturity and memory transfer. Five more genes affect reach,
wiring, relative signaling phase, gain and nutrient cost per growth step.
The [development interpreter](development.cjs) supplies the body, nutrient
stream, two-bud anatomy and available operations. Selection scores meals.
The three winning lineages activated all three switches. A separate control
attached the feelers directly to the juvenile register and matched every
trajectory. Does keeping an old organ ever become expensive enough to
favor replacing it?

## Maintenance between tides

[A nose for life](../docs/volume/lifecycle-lab.html) adds a heritable controller to each frozen adult. Three rows of weights score repair, extension and replacement against waiting at zero. Inputs are a bias, sensitivity loss, injury, core age and extra pair count. A copy bit enables the compiled taste map at each replacement. The environment supplies the wear law, menu and costs. Extension samples the same locations through an additional pair. It adds no new sense.

[Genomes](results/lifecycle_freeze.json) · [Controls](results/lifecycle_controls.json) · [Experiment](../log/2026-12-13/2006-when-should-a-swimmer-retire-its-nose.md)

## What to preserve at the next join

Store an explicit port contract beside a frozen population. Record the reference frame and handedness, signal alphabet and gain, clock origin, sample window, permitted delays, initial history, response to silence, and what is inherited on division. Keep the four-word transplant test. In line 29, A arrived at tick 11 and B at tick 10. A receiver that assumes A comes first would exchange their identities despite hearing both bits.

[Local regulation on a moving body](COURIERS.md) tests the next step. Two cells now choose the splice, recipient and moment of delivery.
