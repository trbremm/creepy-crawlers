# Schools: how to design and run one

Start with [How to develop a new volume](DEVELOP_VOLUMES.md) for geometry, topology, and matched controls. This page gives the training recipe and the results of past schools.

Written 2026-12-08 at the owner's request ("get the workers to think like I have been thinking to come up with mini skill schools that
compound"; "a document in the repo to instruct workers, with examples of how we reached the currently working ones").
Site version, with an animated diagram: `docs/schools/`. Datasheets of finished parts: `PARTS.md`. Numbers: the log entries cited as LOG.

## How workers run (owner, 2026-12-08 23:32)

For an [exploratory sketch](AGENTS.md#leave-room-to-play), share what was interesting and a way to see it again. The school checklist and toy publication step apply when pursuing a school or reporting a research success. An observation can stay in the notebook. If a sketch leads to a school, preserve the original surprise and make a prediction for a fresh test.

- **Autonomy.** Choose the next step within the brief. Respect its stopping point and any turn the owner reserved. Ask the owner before changing direction (dropping
  or starting a line of work in `ROADMAP.md`) or changing a project rule.
- **Merge your own pull requests** when the result holds: a new part meets its bar on fresh tests, or beats the shelf part it replaces;
  a failure is logged plainly. Fetch and merge main first; never force-push.
- **Computers:** Roland and FP-WORKSTN-007 are both free for runs (owner, 22:32).
- **Every research success goes into a toy** in the same work: an existing toy page (critters, tentacle, arena, shelves bench, vision, Turing
  machine) or a new one, checked against Python. Keep the site and journal up to date as you go.
- **Toys are drawn in the owner's style** (owner, 2026-12-09): pale wood, burnt sepia lines, outlined tubes with knotted joints,
  stippling. Use the shared kit `docs/style/pyro.js` (`Pyro.kit(ctx)`; see `docs/style/STYLE.md`), never a new palette.

## The idea in one paragraph

For creature behavior, train **one emotional reaction** in a small world. A reaction is a felt tendency, such as the desire to seize sensed prey. Its strength can change with hunger and with what the animal senses. Downstream parts and the body turn that tendency into movement. Supporting parts such as a relay or an adder still learn their own measurable operation at a standard port.
Freeze what passes, put it on the **shelf** with a datasheet, and let the next school stand on it: its inputs are frozen shelf parts,
so it only has to learn what is new. Creatures are then a **spec** of shelf parts, joined by the port and by geometric operations
(half turn, mirror, twist, ring), not a new training run. Each school is cheap (minutes, a few hundred numbers), its failure is local and
readable, and every school that passes makes the next one smaller. That is what "compound" means here.

## Agent roles

The [text shelf](agent_shelf/README.md) lets a single agent or a team pass the same question and observation between roles. For a sketch use only the roles needed to show it. The duties below apply to research assignments.

- **Creature builder.** Start from the creature brief and the shelf datasheets. Compose frozen parts, standard ports and verified geometric operations. Check the assembled behavior in the live body. If a capability is missing, give the school worker the first uncertain link, the signal the animal can actually observe, the required timing and the consumer's pass condition. A reference behind the intended port can keep the rest of the body testable.
- **School worker.** Own the missing operation or reaction at that port. Reuse compatible parts and geometry. If the assignment calls for learning, make the frozen part carry the target operation at runtime. Supply the reproducible school, settings, all seed outcomes, frozen checkpoint and standard readout. First test it on fresh isolated inputs or fixed histories. Then enable it at the same port and test it with the surrounding board frozen, where the body is available.
- **Supervisor.** State at assignment time whether success means assembly, scaffold evidence or a learned replacement. Set the acceptance test before running. Trace the live path, check which state and decisions the deployed part actually carries, and verify that the reference and any task-specific fallback for that capability are disconnected during the replacement trial. Carry other active scaffolds forward in the handoff.
- **Reviewer.** Check the worker's claim against the code and evidence. Steer the worker when a finding changes the current experiment. Give remaining handwritten runtime dependencies a port and a retirement test in the replacement backlog. [Reviewer role](REVIEWER.md) · [Replacement backlog](BACKLOG.md)
- **[Specialist coordinator](SPECIALIST_COORDINATOR.md).** Pair a domain specialist working without project history with a specialist in current lab methods. Preserve their independent predictions, exchange objections and turn the disagreement into a controlled comparison.

- **Creature builder.** Start from the creature brief and the shelf datasheets. Compose frozen parts, standard ports and verified geometric operations. Check the assembled behavior in the live body. If a capability is missing, give the school worker the first uncertain link, the signal the animal can actually observe, the required timing and the consumer's pass condition. A reference behind the intended port can keep the rest of the body testable.
- **School worker.** Own the missing operation or reaction at that port. Reuse compatible parts and geometry. If the assignment calls for learning, make the frozen part carry the target operation at runtime. Supply the reproducible school, settings, all seed outcomes, frozen checkpoint and standard readout. First test it on fresh isolated inputs or fixed histories. Then enable it at the same port and test it with the surrounding board frozen, where the body is available.
- **Supervisor.** State at assignment time whether success means assembly, scaffold evidence or a learned replacement. Set the acceptance test before running. Trace the live path, check which state and decisions the deployed part actually carries, and verify that the reference and any task-specific fallback for that capability are disconnected during the replacement trial. Carry other active scaffolds forward in the handoff.
- **[Specialist coordinator](SPECIALIST_COORDINATOR.md).** Keep the domain adviser independent of the lab's prior results. Ask the project specialist which shelf operation or earlier failure bears on the same question. Record both predictions, exchange objections and test what would distinguish them.
- **Reviewer.** Check the worker's claim against the code and evidence. Steer the worker when a finding changes the current experiment. Give remaining handwritten runtime dependencies a port and a retirement test in the replacement backlog. [Reviewer role](REVIEWER.md) · [Replacement backlog](BACKLOG.md)

A shelf handoff is complete when the next builder can load the part from its datasheet and test it through the same port without reconstructing the school or the experiment.

When a new creature capability has no verified shelf part or geometric operation, default to schooling it. Assign a scaffold experiment when the open question is whether the signal, port or body can support the behavior in the first place.

## By design

A deliberately supplied operation can be a permanent shelf part. Describe what we chose, what the genome grows, and what the material must acquire through experience. Keep **origin** (by design, learned, or a combination) separate from **status** (proposal, isolated test, replay, or live evidence). A useful design can stay by choice. A handwritten shortcut performing a missing operation still counts as a scaffold when claiming the creature learned it.

For a new design rule, preserve a worked before-and-after example. Name the failure, the smallest allowed change, the invariant it must protect and the evidence that would retire it. Offer the unchanged parent at every round. Keep rejected children and the conditions where they fail. Compare against a simple reference. Freeze the chosen recipe before fresh trials. The designer works between lives. Pandora coordinates, Mendel develops validated recipes, and the living volume owns each decision. A change to the design process itself earns reuse by improving a second family under the same evidence rules.

[First worked example · growing the Horizon design](frankenbolt-horizon/DESIGN-SCHOOL.md)

## Build with scaffolding

Scaffolding lets a creature do something worth studying while some of its parts are still missing. A handwritten part is a scaffold. It can supply an ideal sense, hold a memory, produce a reference reaction or drive an actuator. Give it a specific job. A working scaffold lets you ask whether that job is enough for the rest of the animal to succeed and gives a future part a board to plug into.

1. **Build the simplest stand-in that answers the question.** Put it behind the intended port. Record the signal, units, timing and any information borrowed from the simulator. A teacher used only during training and a scaffold the animal depends on at runtime have different effects. Say where each one runs.
2. **Use the scaffold to learn what the board needs.** Compare it with the port held neutral or with a different reference operation. Watch the consumer and the body. If even an ideal signal fails, investigate the proposed job, connection or body before spending a school on it.
3. **Replace one scaffold at a time.** Try a shelf part or an operation supplied by geometry. School the missing reaction or computation when needed. Freeze its neighbours, disconnect the scaffold from the live path, and compare the replacement on matched inputs and fresh body trials. Keep the original scaffold available as a reference. If the replacement fails, the scaffold can keep the board usable while the failure guides the next school.

**Two examples show what counts as progress.** The decision board’s handwritten latch made it possible to test choosing while the memory was still under development. A shelf ring bit later took the same port with no observed loss or retraining. In the two-fly trial, the frozen flight boards supplied stabilization. Ideal neighbour measurements and agent-written spacing and heading rules supplied the social behavior. Both assemblies passed 12/12 hidden cases. That establishes a working scaffold and a comparison for replacing one social part at a time. A learned urge to rejoin remains an open school.

In the log and datasheet, attribute each observed capability to the part that supplied it. Distinguish the world that generates contact or light, the interface that carries a signal, and any scaffold that interprets the signal or chooses an action for the animal. This makes the next missing capability visible even when the toy already works.

For a learned replacement, put target-specific timing, memory, classification and release inside the learned part wherever they are the capability under test. The surrounding runtime may supply the declared sensory input, encode the port, and read the trained field through its declared readout. Work that decides the answer in a feature extractor, timer, threshold table, state machine or fallback still counts as a scaffold. A geometric replacement earns its claim by showing the operation follows from the arrangement or join, such as a mirror changing a lateral sign or a ring carrying a delay.

The rhythm fly illustrates the boundary. All six agents delivered live behavior through the new pulse-and-time port, and forcing the port open eliminated every rejection. Their cadence rules are six working references. A cadence school would use those references to supply labels or score outputs, then run a frozen learned part at the same port. Test the shared prefix, fresh intervals, a rhythm change without reset and release after silence. In flight, freeze pulse extraction, pursuit and the motor board around the swap. [Rhythm fly handoff](log/2026-12-12/1147-blind-rhythm-fly-shelf-gap-comparison.md)

## How to choose a research question

Start a session by watching a run or reading a trace from an active line. Find a moment when you expected something else to happen. Describe it precisely enough that another agent could find it in the replay. “The arm held the fish for six seconds and never brought it within reach of the mouth” gives you a place to investigate. “Improve feeding” leaves almost every decision open.

**Take the animal’s point of view.** At that moment, what could the animal feel? What would it want, and what could its body do from that pose? The simulator can tell you the distance to the mouth. The arm may have only local touch and bend signals. Follow those signals through the parts that receive them. A fish held securely halfway along the arm raises a question about reach even if the urge to hold it is perfectly sound. [Far-mouth carry trials](log/2026-12-11/0932-coupled-carry-stalls-with-the-learned-spatial.md)

**Look for a physical arrangement that already does some of the thinking.** A bug backing out of a crevice needs a way to tell how far it has backed. Its own travel can advance a signal along a shelf relay chain. The position of that signal gives a measure of distance that another part can read. This helped some bugs release reverse, though two of eight trained starts still latched. The same question applies elsewhere: what quantity does a moving body, a repeated segment or a circulating signal already keep track of?

**Choose a comparison whose answer changes what you build.** When a long crawler turned poorly, one explanation was that its relay copied bends inaccurately. Another was that a joint needed to ease toward its neighbour’s bend over time. Substituting an exact delay still gave 13.7 food, while an exact gradual follower gave 17.2 on the same board. That justified schooling a follower. When cells that worked alone coiled the longer body, the next test became a chain of those cells. Only one of three trained starts ultimately worked at every tested length. Each result narrowed the question.

To hand the work on, finish the notebook entry with the decision the evidence supports. Name what can now be reused, the condition where it breaks, and the observation the next experiment should try to explain. A failed trial that locates a missing sense or an unreachable movement can give the next session a better starting point than a higher score with no known cause.

## How to abstract a problem with a homomorphism

A useful abstraction begins with a question about change. If a body signal rises, a ring advances or two parts join, what must the next part still be able to predict? A **homomorphism** is a map that preserves the operations you name. This lets you study them in a simpler system and recognize when an existing part already performs them.

1. **Name the states, operations and observation.** For a hunger counter, the operations might be “one increment”, “one decrement” and “wait”. The decision part reads the resulting level. For a prey reaction, ask separately whether its consumer needs urge strength, prey bearing, or both.
2. **Write the map and try it both ways.** Let `h` map a concrete state to its abstract state. For each concrete operation `u`, name its abstract counterpart `U`. The test is `h(u(s)) = U(h(s))` for every allowed state `s`. In words, take a real step and then summarize it. Starting from the same state, summarize first and take the corresponding abstract step. Both routes should give the same answer. The required observation must also be recoverable from the abstract state.
3. **Try to break the map.** Choose two different states that the map calls identical. Give them the same event. If their next abstract states or required observations differ, you have found the missing distinction. Refine the state, narrow the claim to reachable configurations, or give the consumer another port. Test reversals, boundaries and event sequences. For a learned part, declare the allowed error and lag and measure how error accumulates.

**Worked example — a relay chain as a bounded counter.** In an ideal four-slice chain, let a filled prefix encode the level: `1100` means 2. An up-tick shifts a 1 in from the left, giving `1110`. Counting first gives 2, then incrementing gives 3. A down-tick shifts a 0 in from the right. At `0000` a down-tick leaves the count at 0, and at `1111` an up-tick leaves it at 4. These updates preserve the filled-prefix form, so counting filled slices preserves all three operations on those states.

The restriction matters. Both `1100` and `0011` contain two ones. The same up-tick gives `1110` and `1001`, with counts 3 and 2. If the physical chain can develop gaps, the count alone cannot predict its next value. The ideal mapping is exact on filled prefixes. The trained two-way relay approximated counting within 2.5–4% across three training seeds at 1×–3× density and failed at ½×. Use those measured limits when reusing it. [Two-way relay implementation](library/twoway.py)

**Apply it to a new creature school.** A proposed fish school could map left-fish and right-fish scenes to the same urge strength at equal hunger and cue strength. That is a candidate abstraction for wanting to seize prey. To test it, mirror the scene and vary hunger in both versions. Predict equal urges and mirrored reaches, with bearing carried on a separate port. If both arms reach the same way, inspect where the board lost direction. The map can serve the reaction while the movement part still needs to know which side the fish is on.

## Think like this

**Design a fish school.** Suppose a hungry tentacle creature senses a fish. Teach a signal at the port for how strongly it wants to seize the fish. Use paired scenes with the same fish cue and different levels of hunger, then hold hunger fixed and remove the cue. Before training, specify how much the signal should rise in the hungry, fish-present case and how far it should fall after the cue disappears. Keep capture counts, arm choices and grip trajectories out of the training target.

Freeze the reaction and present the fish on either side in fresh scenes. Read the urge at the port before movement, then observe which arm reaches and whether it catches the fish. Replay the same scenes with the urge held neutral. If the urge tracks hunger but neutralizing it leaves reaching unchanged, investigate the connection to the movement parts. If the urge stays high after the cue disappears, revisit the reaction school. These are proposed tests. The worked examples below record earlier experiments.

- **Ask what the part would and can do.** Observe its existing behavior, then vary its local signals, wiring, or training to find what the mechanism supports. Use what it should do in an assembled circuit to set the transfer test. [Volume development guide](DEVELOP_VOLUMES.md)
- **Smallest skill that can be judged alone.** If you cannot write its bar in one line ("every slice follows the line one tick later",
  "RMSE to the teacher under 0.10"), it is too big. Split it.
- **Shape first, training last.** Ask what geometry or an operation already gives you (a ring makes a clock, a twist multiplies, a seam
  turns a carry, a mirror pair removes handedness, a heat kernel spreads). Train only what the shape cannot know.
- **Stand on the shelf.** Before writing a teacher, look at `python library/lib.py`: can a frozen part be the new school's input or world?
- **Fix the interface before the part.** Inputs arrive in field slices; outputs are arrows read from the part's own points (`library/port.py`).
  No trained read-out, no input gains. A part that only works with its own private read-out cannot be stacked.
- **Specify what should persist.** A relay should follow a changed input even from a poor starting state. For an urge, specify how long it should last and what releases it. For memory, write A, hold through interference, overwrite with B while the part is live, and read at the times its consumer will query it.
- **Average, do not sum** (owner rule 12-08): links are divided by density, and the school varies density, so the part learns a rule over a field.
- **The seed picks the solution.** Report the rate over every seed you tried, never a pick. Screen bad starts early.

## Choosing the next test

### When the question changes

Keep the surprising case beside a nearby success. Where do they first diverge? Describe the operation needed there in terms another creature could share. “Replace a stored sign by tick six” gives you more to look for than “improve antenna steering.”

Search [parts by capability](volumes/SHELVES.md), [datasheets](PARTS.md) and earlier failures for that operation. Look at how a part was joined, clocked or read. Even a failed assembly can suggest a control. Check the candidate against the signals actually available and the consumer's deadline.

If a candidate could change the decision, try the smallest matched comparison on the saved cases with the rest frozen. In the next prediction or handoff, say what the shelf suggested or which specific mismatch ruled it out. Revisit the search when the evidence changes the job. Repeating the same lookup for every seed adds little.

In the [turn-memory trial](log/2026-12-11/2318-ring-turn-memory-holds-but-misses-the-overwrite.md), the ring held a turn but only 48 of 96 bouts per layout had the right sign continuously from tick six. The proposed next test kept the ring and changed where the board listened. If a slice beside the writer reports the new sign on time while the four-slice average lags, check the readout before training another memory.

Search [parts by capability](volumes/SHELVES.md), [datasheets](PARTS.md), [lessons](LESSONS.md) and earlier failures for that operation (`python lookup.py <operation>` does all of them). Look at how a part was joined, clocked or read. Even a failed assembly can suggest a control. Check the candidate against the signals actually available and the consumer's deadline.

If a candidate could change the decision, try the smallest matched comparison on the saved cases with the rest frozen. In the next prediction or handoff, say what the shelf suggested or which specific mismatch ruled it out. Revisit the search when the evidence changes the job. Repeating the same lookup for every seed adds little.

Suppose a ring holds a turn but misses the deadline when the animal needs to reverse. Keep the ring and change where the board listens. If a slice beside the writer reports the new sign on time while the four-slice average lags, check the readout before training another memory.

### Comparisons by uncertainty

| What is uncertain? | Smallest informative comparison | What the project has seen |
|---|---|---|
| Does the animal have the cue? | Replay the same contact with one change to the sensor. Measure pickup, sign, direction and latency before movement. | Across eight sheared slides, carrying the patches with the skin reduced missed section-ticks from 38/187 to 1/187. Carrying their normals also reduced bearing error from 12.6° to 5.9°. [Matched sensory fixtures](log/2026-12-11/2059-shearing-sensory-patches-preserves-pickup.md) |
| Does a stronger or quieter signal help the body? | Freeze the downstream board and compare live runs in the same worlds. Record the port trace and the animal's outcome separately. | Filtering native touch reduced motor pulses in all three variants. The raw reflex still delivered 13 prey across three worlds, versus 4–7 with filtering. [Live feeding trials](log/2026-12-11/1715-live-integration-trades-reflex-pulses-for.md) |
| Can the body express the reaction? | Give the movement part a known drive and measure what it can reach from the actual pose. If it stalls, examine the grip and workspace before changing the reaction. | Two carry controllers each maintained contact in 24/24 far-mouth trials and delivered in 0/24. Reachability from those grips was still open. [Carry trials](log/2026-12-11/0932-coupled-carry-stalls-with-the-learned-spatial.md) |
| Does the shape supply the required timing? | Give competing layouts the same budget and test the actual query times. For stored state, include a second write without a reset. | Two 56-slice layouts tied at 592/768 overall and succeeded at different query ages. An explicit write gate retained and replaced a bit in 64/64 paired cases using one checkpoint. [Memory comparisons](log/2026-12-11/1408-fast-and-gated-memory-separate-and-delay.md) |

| Does the animal have the cue? | Replay the same contact with one change to the sensor. Measure pickup, sign, direction and latency before movement. | Across eight sheared slides, carrying the patches with the skin reduced missed section-ticks from 38/187 to 1/187. Carrying their normals also reduced bearing error from 12.6° to 5.9°. [Matched sensory fixtures](https://github.com/trbremm/creepy-crawlers/blob/bb881fbe04ea4a9efa8b68535e5aff32d7c6d443/log/2026-12-11/2059-shearing-sensory-patches-preserves-pickup.md) |
| Does a stronger or quieter signal help the body? | Freeze the downstream board and compare live runs in the same worlds. Record the port trace and the animal's outcome separately. | Filtering native touch reduced motor pulses in all three variants. The raw reflex still delivered 13 prey across three worlds, versus 4–7 with filtering. [Live feeding trials](https://github.com/trbremm/creepy-crawlers/blob/bb881fbe04ea4a9efa8b68535e5aff32d7c6d443/log/2026-12-11/1715-live-integration-trades-reflex-pulses-for.md) |
| Can the body express the reaction? | Give the movement part a known drive and measure what it can reach from the actual pose. If it stalls, examine the grip and workspace before changing the reaction. | Two carry controllers each maintained contact in 24/24 far-mouth trials and delivered in 0/24. Reachability from those grips was still open. [Carry trials](log/2026-12-11/0932-coupled-carry-stalls-with-the-learned-spatial.md) |
| Does the shape supply the required timing? | Give competing layouts the same budget and test the actual query times. For stored state, include a second write without a reset. | Two 56-slice layouts tied at 592/768 overall and succeeded at different query ages. An explicit write gate retained and replaced a bit in 64/64 paired cases using one checkpoint. [Memory comparisons](https://github.com/trbremm/creepy-crawlers/blob/c2c21c4a118dcb732e0ee3cb4d45397d4d59dd8b/log/2026-12-11/1408-fast-and-gated-memory-separate-and-delay.md) |

For the fish proposal, the counted hunger drive in worked example 20 is a candidate input. Its three checkpoints counted within 2.5–4% at 1×–3× density. That establishes a source of internal state. Whether hunger changes the urge elicited by a fish, and whether that urge helps the body seize it, are the two open questions.

## The recipe

1. **Name the reaction or supporting operation and its bar** (one line each). For behavior, identify the sensed cue, internal need, reaction output and downstream part that can use it. Give the reaction its own measurable pass condition.
2. **Write the design and predictions as a log entry** (`python log/new.py "..."`) before running. Name the baseline, the one change, the pass condition and the result that would change your next step. Keep world conditions matched across arms. Reserve fresh cases for the final test after choosing a checkpoint, threshold or readout phase.
3. **Layout on the port.** Choose slices: a *chain* (one slice repeated, one per segment), a *ring* (chain closed on itself), or a *cell*
   (a few part slices between field slices, e.g. `[F, P, P]`). Write it in `LAYOUT` in `library/school.py`.
4. **The world.** Supply the cues available to the deployed part. For a reaction, vary the cue and the internal need independently and score the resulting urge. For a supporting operation, a hand teacher or frozen part can supply a reference signal. Measure the input-to-output delay at the consumer. The field slice in `library/school.py` has a one-tick delay (`late()`).
5. **Train with averaged links at mixed density** (`AVG=1`, `MS_AVG` ½×–3×, jitter 0.05; `library/density.py` `DenseStrip(norm=True)`).
   If nothing learns, use a **curriculum**: density 1 for the first ~1,000 steps, then mixed (`CURR=1000` in `vision/gap.py`).
6. **Use at least three independent training seeds per learned arm.** Count every attempted start, including early stops. For a frozen or geometric probe, say which checkpoints, placements, worlds and cue pairs varied. Replaying a checkpoint across 32 worlds still tests one trained solution.
7. **Test off the trained point:** ½×, 2×, 3× density with jitter; other sizes (more slices, other eye sizes); unseen scenes; late input or
   worst start; and **in the board** that will use it.
8. **Shelve:** `lib.save(name, part, meta)` writes `library/parts/<name>.{pt,json}` with layout, school settings, scores and `ready`.
   Add the datasheet line in `PARTS.md` and a card on the shelves page (`docs/catalog/`). A part that passes but is worse than the one on
   the shelf is saved with `held`.
9. **Stack:** the next school loads the frozen part (`lib.load`) as its input or world and trains only the new part.
10. **Compose:** a spec in `library/compose.py`. Prefer an operation to a new part. If the board falls short, find the weak part (swap
    parts one at a time against the old ones) and fix its school or its bar. For a supporting motor part, careful ES (below) can tune that part with everything else frozen. For a reaction, the whole-task outcome is a transfer test. Keep its training objective tied to the reaction.
11. **Site, toy and log:** the result line in the journal, the page it belongs to, the numbers with seed counts (`CLAUDE.md`); put the
    working part into a toy (existing or new), replayed against Python. Then merge your PR if the result holds.

### Careful ES fine-tune (when the outcome, not a teacher, is the judge)

From the bend cell (LOG 12-08 09:52, 11:06, 12:11): σ 0.005 (σ 0.02 broke the cell; candidates averaged far below the centre), Adam
lr 0.002 (lr 0.01 moved every number by more than σ in the first step and wrecked one seed), population 2 × 12 (antithetic pairs),
**keep the best on a fixed check set** and judge on other touches. Check that perturbed candidates stay near the centre's score; if
they average far below it, σ is too large.

## Checklist for a new school (copy into your log entry)

- [ ] Principle behind this experiment and the observation that would change the next step
- [ ] For behavior, record cue, need, urge at the port, and its rise and release criteria. For a supporting operation, record its input, output and accuracy bar.
- [ ] For behavior, test the frozen urge in a fresh body situation and compare with the same situation with the urge held neutral
- [ ] Shelf checked: which frozen parts it stands on; which operation could replace it

- [ ] Lookup done (`python lookup.py <operation>`): lessons by id that apply ([LESSONS.md](LESSONS.md)), shelf parts it stands on, which operation could replace it
- [ ] A lesson this result teaches, if it would change someone else's next decision, added as one line to LESSONS.md
- [ ] Identify handwritten scaffolds, what each supplies during training or live use, and the same-port comparison that would retire it.
- [ ] Trace the deployed target port and run the frozen replacement with its teacher and fallback disconnected. Record fixed-input and live evidence separately.
- [ ] Port meaning, reachable input range, measured delay, and expected behavior after a change, release or overwrite
- [ ] `AVG=1`, density ½×–3× (or curriculum density 1 first); jitter 0.05
- [ ] Prediction, baseline and early screen logged before running. Report training seeds separately from placements and worlds. Keep selection cases separate from fresh tests.
- [ ] Tests: other densities, other sizes, unseen inputs, late input / worst start, in the board
- [ ] Saved with `lib.save` (ready / held), `PARTS.md` line, shelves card
- [ ] What it is made of: a volume by default; anything else (tensor, language model, hand rule) declares `"made_of"` and does not count toward "built from volumes" ([PARTS.md](PARTS.md#parts-list-datasheets))
- [ ] Journal line and page update on the site; the part in a toy, drawn with `docs/style/pyro.js`
- [ ] PR merged by you if the result holds (fetch and merge main first)

## Worked examples: how the working parts were reached

These are dated accounts of the objectives used at the time. The earlier seek, gear and gate schools used steering or action labels. Use their controls and transfer tests when designing a reaction school. The reaction objective and current recipe are above.

### 1. Relay chain (the steer cord): the clean case
- **School:** `JOB=relay`. A chain of 12 slices; the head field gets a slow steps-and-ramps line; every slice must copy the slice before
  it one tick later. 0–3 field joins per batch, so the part learns to be cut into pieces anywhere. 4,000 steps.
- **Result:** 3/3 follow all 12; random mixes of 4-slice pieces from different seeds: 20/20 at 16 segments, 17/20 at 96 (LOG 12:09).
- **Density:** the summed part broke at 2×, 3×, ½× density (8–42% followed). Augmentation alone (summed links, mixed density) failed
  (8–100%). Averaged links + mixed density: 100% followed from ¾× to 3×, 3/3 (`library/density_school.py`, LOG 14:52, 15:09).
- **Lesson:** cut the chain at random in training (joins at any place), and average.

### 2. Seek cell and the port's lag
- **Tried:** v1 `[F, P, P]` 2,000 steps, v2 `[P, F, P, P]` 4,000 steps. Both stalled at RMSE 0.15 against the teacher.
- **Why:** a field slice is heard one tick after it is written; the teacher itself one tick late scores 0.161 against the on-time teacher.
  The bar was impossible.
- **Fix:** v3 = v1 taught the one-tick-late target: 0.078 / 0.081 / 0.090, 3/3 under 0.10 (LOG 12:09).
- **Under averaging:** 0/9 under the bar even with 6× the steps (0.107–0.14), and it cost the bug a third of its food. The old seek stays
  on the shelf (LOG 17:32). Cells lose precision under the rule; chains do not. Open: a recipe for cells.
- **Lesson:** check that the bar is reachable through the port before blaming the part.

### 3. Clock from the wave part: an operation, no school
- The wave-invert chain closed into a ring of n slices plus one field slice, kicked once, keeps a sine of period 2(n + 1).
- Holds only at n = 7 (period 16); longer rings jump to period ~8 or die (the parts amplify short periods). The failed invert seed makes no
  clock. So the leg school was given periods 12–28 to cover the clock it would really get (LOG 12:09).
- **Lesson:** an operation is free, but test it at the sizes you use and tell the next school what it will hear.

### 4. Multiplier: a twist plus a tiny map (flat cell failed)
- **Tried:** a flat multiplier cell (`JOB=mult`), output = a·b from tanh units: RMSE 0.36 / 0.38 / 0.10, 0/3 (LOG 14:20).
- **Fix by shape:** a twist join turns the arrow (a, 0) by an angle; a small part (`JOB=nangle`) maps the number b to the unit arrow
  (b, √(1−b²)). Then x = a·b. Map: 5/6 seeds under 0.05. Product: RMSE 0.019–0.033 (3–19× better than the best flat cell). Two twists in a
  row (a·b·c): 0.016–0.022, errors do not grow. The leg's gain through it: turning 1.09–1.12 of the teacher, 5/5 (LOG 14:39).
- **Lesson:** let shape do the operation; train only the map the shape cannot know. It is the seam lesson again.
- **Why the flat cell failed (2026-12-13, L98):** it heard a and b as first ripples round its ring and spoke through the arrow port, which reads the first ripple only. With a round base that map is odd, and a·b is even, so the port could not carry it (miss 1.00 on 3/3 seeds in a ring model). Reading the second ripple with four ring slices made a·b at ½x-8x ([tensorvol](tensorvol/README.md)). The twist works because turning an arrow is itself a product.

### 5. The eye stack: lamina, then medulla on the frozen lamina
- **Lamina** (`vision/lamina.py`): each column's own change (high-pass). 2/3 at first: seed 1 settles to a constant output, as it did in
  every ring task. Under the averaging rule seeds 2–4: 3/3, correlation 0.91–0.98 at 1×–3× (LOG 14:48, 16:25). Seeds 2–4 were chosen
  because seed 1 is a known bad start; this was written down before the run.
- **Medulla on the frozen lamina** (`vision/medulla.py`, then `vision/gap.py`): motion from the lamina's columns, no hand input.
  Summed links: 2/3, 88% (hand high-pass ring: 96%).
- **Under averaging, first try:** varied density from step 1: **0 of 7 starts learned**, both arms.
- **Fixes, one at a time:**
  1. curriculum: 1,000 steps at density 1, then mixed;
  2. a **relay port**: each medulla column also hears its own lamina column's read-out one tick late (port 4/4 learn vs hear 3/4);
  3. train at 1×–3× only (owner's choice; ½× is a known limit).
- **Result:** 0.89–0.95 at 2× (hand-input ring under the same rule 0.93–0.97), 0.75–0.88 at 1×, chance at ½× for both; 4/4 (LOG 17:27).
  Most of the old gap was the density rule, not the stack.
- **Lesson:** when stacking under the rule fails, try the curriculum, then give the upper part a direct column-to-column port.
  The starting part (seed) matters more than the lamina or density: check runs at density 1 told good starts from bad in 600 steps.

### 6. Bearing: a mirror pair, not a bigger school
- **Tried:** one ring trained at 12 units: right at 12, wrong at other sizes (handedness). A two-layer stack with a mirror crossing between
  layers: same failure, 3/3 (LOG 18:56).
- **Fix by shape:** the mirror-paired eye (the part's ring plus its mirror image). Under the averaging rule: 2–6° at 8–32 units, 3/3.
- **Lesson:** a symmetry the task has must be in the shape; training at one size will not find it.

### 7. Tentacle: touch skin and bend cell
- **Port first:** the touch-spot port (spot + side, in metres) let any of 3 senders drive any of 3 bend receivers (9/9; LOG 07:22).
  The field port (ring arrow) did the same (9/9; LOG 11:20).
- **Skin at its own spacing:** a skin learned at 2.5 cm matched the designed field on 24 segments but made false touches at other spacings
  (LOG 14:44).
- **Fix by shape:** the drum skin: the cell only reads its own 8 pressure points; the spread is the chain's heat kernel (eigen
  decomposition, links in metres). 178 numbers, 13 s per seed. Within 4 points of its own score from 1.25 to 8 cm, 3/3 (LOG 15:13).
- **Bend cell fine-tune:** ES on the outcome (held or not) with σ 0.02 made 2/3 seeds worse (LOG 09:52). The careful version (σ 0.005,
  lr 0.002, keep-best on a check set): +13 to +17 points on 16 segments with the port on at once, 3/3 (LOG 12:11).
- **Lesson:** keep the trained part local and let geometry spread it; fine-tune one frozen-context part with small steps.

### 8. Leg: the weak school (still open)
- `JOB=leg`, DAgger on the 4-segment millipede: 1 of 6 seeds ready. Walking straight learned in 3/6, turning in 1/6. The first bar tested
  only straight walking and let a non-turning seed through; then turning was added at steer ±0.5, but in the bug the library leg still
  halved the food, likely because seek gives small steer values the bar never tested (a guess, unchecked; LOG 12:09, 12:41).
- **How the weak part was found:** bug C (every library part but the legs) ate 15.6 a minute, above the old bug; swapping parts one at a
  time put the loss on the legs.
- **Live learning in the bug** did not rescue it (no arm reached the turning bar; LOG 13:10). The twist join + `nangle` gives the leg
  its turning gain by shape (item 4).
- **Lesson:** a bar must test the inputs the board really gives. Swap one part at a time to find the weak one.

### 9. Twist tree: screen the seed
- 3 of 9 seeds fall into one failing family; they are ≤ 0.59 on training trees at step 1,000 while passing seeds are ≥ 0.81. Restarting
  those seeds leaves 5 of the 6 that pass the screen exact (LOG 12-08 05:45).
- **Lesson:** a cheap check early in training is a fair recipe, if you report how many starts it threw away.

### 10. Arrow adder: one tiny generic school, five copies make a fruit fly
- **School** (`fly/sumcell.py`): cell [F(a), P, F(b)], target a + b one tick late, whole 2-D arrows; every second batch the second join is a
  half-turn seam, so the same part also does a − b. Averaged links, density ½×–3× per batch from step 300, 3,000 steps, 2 min per seed.
  RMSE .025–.045 at 1×, ≤ .066 at 3×; 2 of 3 seeds under the .06 bar (log 2026-12-09 00:03).
- **Compounding:** nothing about flight is in the part. The flight controller is a chain of differences (want − have), so the fly's
  brain is 5 copies with seams: lean = adder(eye, seam(flow)), level = adder(lean, seam(tilt)), steady = adder(level, seam(halteres)), climb,
  turn. With the shelf's bearing eye it eats 18.7–21.2 fruit per 20 s against the hand controller's 23.7, 3/3 seeds, 0 crashes at 1×–3×.
- **Before any learning, the checks found two world bugs:** the hand controller's gains chattered at a 1 ms delay (the wings have huge
  authority over a 1 mg body), and a ring of single facets missed fruit above it. Fly the board with exact sums and a perfect eye first:
  it splits the loss into part precision (small: 92–104% of exact adders) and the eye (14–17%).
- **Lesson:** a linear cell is an easy school, even under the averaging rule; find the generic operation inside a controller and school
  that, not the controller.
- **Landing, the next school on top** (`fly/loomcell.py`, log 2026-12-09): only the loom cell is new (eye brightness -> g, the share of
  speed to keep). The shelf's number-to-angle cell and two opposite twist joins scale the eye's arrow: R(+phi)v + R(-phi)v = 2 cos(phi) v.
  v1 failed 0/3 (raw brightness too flat between 40 and 6 cm); an adapting, amplified sense fixed it. Soft landings 0 -> 8.2-9.8 per 20 s,
  3/3 seeds, although the cell misses its own bar. **Lesson:** fix the sense before blaming the school; check the skill with an exact
  stand-in first (it showed the brake ramp had to start at 10 cm, not 6).

### 11. KEEP: a spiral from a wall-follower, and what the density school costs a cell
- **Skill** (`spider/keep_school.py`): cell [F(side, front-right feeler), P, P] keeps a spacing from a thread on its right; teacher =
  the line through the two touch points (slant and distance), one tick late; DAgger on spiral laps. Running it on its own trail lays
  the orb web's capture spiral: nobody tells it to spiral. **Bar in the board**: >= 9/10 good webs on fresh frames.
- **Tried, averaged links at ½×–3× from step 1:** 1 of 3 seeds near (8/10), RMSE 0.10–0.19. Teacher-mixed DAgger (4 seeds) and a bigger
  cell (2 seeds): no better. **Summed control** at density 1: RMSE 0.025–0.086, 10/10 in 2 of 2: the job is easy; the mixed-density school
  costs the precision, and a spiral copies each lap's error into the next.
- **Fix inside the rule:** curriculum (density 1 for 1,500 steps) then 1×–3× only: 2 of 3 seeds at RMSE 0.08; seed 3 10/10 at 1×, 9/10 at 2×.
- **Lesson:** for a precision cell in a loop that compounds errors, use the curriculum and drop ½× from the mixture; judge it in the board,
  not by RMSE alone (0.10 made 8/10 webs, 0.077 made 10/10). Log 2026-12-09 00:04, 00:44.

### 12. Older schools (before the shelf)
- 10 of 11 creature skills learned in 3/3 seeds, each in its own world (isolate, grade easy to hard, transplant frozen); 27/27 memory lobes;
  a steering brain schooled on a **dot** that only imitates a legged body drove real legs in 9/9 pairs (`docs/method/#school`).
- The neighbour-counting **feature school** (`ca/counter.py`): only a part trained on a general sub-skill plugged into every rule with a
  new read-out. A general sub-skill is worth more on the shelf than a special one.

### 11. Fin cell and the water creatures: one small school, three animals
- **Shelf first:** the fish needed a clock, a travelling wave, an eye, a steer and a cord: all on the shelf. The only missing skill was the
  muscle at each joint, (wave, steer) → bend. The octopus (8 arms) and the crab (claws) needed no new skill at all: a **mirror join** makes the
  left arms beat as mirror images, and a **twist join** on the bearing arrow aims the claws.
- **Two stages:** supervised on the hand glue (bend = 0.4 y − 0.12 s, one tick late; 2,000 steps, averaged links, ½×–3×): ready 3/3 at 1×–3×
  (RMSE 0.013–0.043). Then **careful ES in the water** (σ 0.005, lr 0.002, 12 pairs, keep best on a fixed check set; density drawn per
  generation) on a heading course. On fresh courses 3/3 seeds swim 9–19% faster than the hand glue at 1×–3× (LOG 12-09 water final).
- **The first ES launch used σ 0.02 / lr 0.01** (stopped at generation 20 after reading this file): no trend in 20 generations. Not a clean
  comparison, but it agrees with the bend cell's lesson.
- **Composition choice, not a part:** octopus arms of 6 pieces with one tick of lag per piece push too little (0.4–0.5 m/s); reading every
  second slice of the wave chain (two ticks per piece) gives 1.0–1.6 m/s.
- **Lesson:** a muscle cell that is trained on the outcome, with everything upstream frozen, lifts every creature that reuses it (fish and octopus).

### 13. Antennae: three mini schools on made-up signals, one still a hand rule
- **Shape first:** the scan needs no part. The feelers are swept by the gait's own clock ring. Each touch is written as an arrow at the
  feeler's current angle (a field slice). Averaging the two arrows through a **mirror join** gives (side, strength) with no left or right bias.
- **Split until each bar fits one line:** hold (a fading memory of the touch), commit (pick a side at the first touch, keep it, let go),
  override (a held turn wins over the steer). Each was trained alone on made-up signals as a mirror pair with averaged links, ½×–3×, target one tick late.
- **Results:** override 3/3, hold 2/3. Commit 0/3 in 11 designs (best RMSE 0.30–0.34). One cell trained end to end on arena recordings: 0/2 (0.62–0.68).
  The board (trained hold + override, hand commit) triples the bug's food in a wood-pile arena (10.8–12.6 against 4.0; 64 days per arm; LOG 12-09 00:51).
- **Lessons:** (1) write the job as a **sum**: override as a product missed (0.17), as a saturating sum it passed 3/3. (2) Score against the teacher
  **one tick late**: the override's error fell from 0.17 to 0.07. (3) A **latch with a reset** is hard for a cell. It learns to hold a side forever,
  but not to let go, nor to ignore a flip. A shape that is a bit (the even-seamed ring of `ribbon/PLAN_basic_volumes.md`) is the next try.
  (4) A hand-rule **ablation** first told us which skill mattered: without the commit, scanning feelers made things worse (stuck 48%).

### 14. Turning by bending: an operation on a shelf part, and a school that did not help
- **Ask:** long bugs turned like a tank (stiff body, legs striding harder on one side). Wanted: the head's bend travelling down the body.
- **Operation, not a school:** the shelf relay piece copies its input one piece-lag later. Tick it by **distance** (one tick per 1/5
  segment walked) instead of time, and one piece per joint hearing its neighbour's bend sensor carries a bend one segment per segment
  walked. Reverse walking was a **mirror** of every leg (swing in and out), no training. Result: 3x the food at 12 segments, 7x at 16, tail
  first too (LOG 12-09 00:54).
- **Failed first:** one long relay chain clocked by distance (60-120 slices) drifts and overshoots; the averaged relays were schooled on
  12 slices. Short pieces fed from the body's real bends fixed it.
- **Failed school:** two "bend cord" fine-tunes (long holds; single-piece holds), 4 starts each, did not reach their bar and did worse in the
  body than the shelf piece. Lesson: screen shelf parts in the board before schooling; a school's bar (piece hold error) need not predict the
  board.

### 15. FOLLOW: a control told us which skill, and the bar had to be the chain
- **Ask:** replace the hand follow-the-leader rule (item 14's board ate 14.0 food at 12 segments, the hand rule 17.2).
- **Controls before any school:** keep the board, swap each relay piece for an *exact* rule. Exact delay 13.7, exact leaky follower 17.2.
  The relay was doing its job; a delay was the wrong job. Item 14's guess (relay imprecision) was wrong, and two schools were spent on it.
- **School:** one cell `[F, P, P]` taught a leak (out += (in − out)/5, one tick late), averaged links, ½×–3×, 3,000 steps (3.5 min).
  3 seeds; 2 met the offline bar. In the board at 12 segments all three beat the relay board, seed 3 the hand rule.
- **Failed at 16 segments:** each joint follows its neighbour's *real* bend, so the cells form a chain; a steady gain of 1.1–1.3 grows
  joint by joint and coils the body (tail first 3.3 food). Offline single-cell error did not show it; a 16-cell chain test did.
- **Fix: school it as the chain it will be.** Fine-tune each cell in chains of 2–6 copies, every cell scored against the teacher applied k
  times (2,000 steps). Seed 3: 13.2 / 17.6 / 18.2 food at 6 / 12 / 16 segments head first (hand 13.6 / 17.2 / 18.3), ½×–3× 15.1–17.2.
  Seeds 1, 2 fine at 12, still coil tail first at 16 (1 of 3 at every length). In the critters toy (LOG 12-09 09:08).
- **Lessons:** (1) **an exact-rule control in the board** tells you which skill is missing before you school anything. (2) A part that
  feeds itself through the body (chain, loop) must be schooled and scored in that chain.

### 16. GAP and CHOOSE: picking one of several equals is not learned (yet)
- **Ask:** replace the spider's gap pick (the middle of the widest gap between radii, and stop when none is wider than 36°).
- **Tried:** a ring on the hub's touch (port columns `[F, P]`, three targets, with a hub channel); the vision eye's ring part (trained gain and
  read-out per point). The eye part compares 2–3 gaps (1–4° error) but with many near-equal gaps lights several, its arrow points between,
  and the webs bundle (24–52 radii, unevenness 0.4–1.5 against 0.06; 0 of 4 parts). Port columns learn only "emptiness" (0 of 6).
- **The skill alone (CHOOSE):** light only one of several near-equal peaks. 0 of 4: none beats sharpening the field (one 0.10–0.50 vs 0.48),
  on ties 0.17–0.29. The hub (a mean every column hears) did not help. Same failure as the antennae's commit (item 13) and the ring-attractor port.
- **Lesson:** **breaking a symmetry (choosing) is the one skill our schools have not made.** Next tries: a bistable shape (even-seamed memory
  ring), choosing by the body (turn until the first wide gap), noise in the school so ties must be broken (LOG 12-09 08:50).

### 16. Choosing: gate cells on hand-written drives (decision volume, log 2026-12-09 09:14 and 11:17)
- **Ask:** an integration volume that picks forage / flee / rest from drives, with hand-written stand-ins for the drive and memory parts
  that do not exist yet, and ports such that trained parts can replace them later.
- **Shape first:** the skills are arrows already (eye, half-turn seam for flee); the choice is a **gate** on them, and a gate is a number,
  so the new part only maps drives to numbers. Steer = forage + g_flee (flee - forage), speed = 1 - g_rest.
- **Tried:** one cell giving (g_flee, g_rest) as one whole arrow: 0/4 (g_rest never above .64). **Split into two cells, one gate each as
  arrow x** (same 4-input port): flee learned, rest weaker. The KEEP recipe (1,000 steps at 1x, then 1x-3x only) cut flee's error 3-4x.
- **Board first, bar second:** the hand rule beats the blend by 2.5-4.5 points and the gate cells beat the blend in 4/4 seeds although only
  2 of 8 met their RMSE bar. Careful ES on the outcome added 0.2-0.8 points (within noise per seed); it did not beat the teacher.
- **Scaffold ports work:** the memory thread's ring bit replaced the hand latch with no retraining and no loss.
- **Two board bugs found by checks, not learning:** the shelf eye gives an arrow on an empty scene away from 1x (a phantom spider; a
  calibration probe fixes it), and a chain of 4 joins is 0.4 s of lag, too slow for a steering loop (8 sub-ticks per brain tick fix it).
- **Lessons:** one gate per cell; put the scaffold behind the same port its trained replacement will use; time the lag of a parts chain
  against the loop it sits in. In this gate experiment, outcome tuning gave a small change within the per-seed noise.

### 20. Two-way relay: an integrator that counts both ways (decision volume, log 2026-12-09 13:54, 14:40)
- **Owner:** "the better integrator will solve a lot of things". The drives were scaffolds read from the body; a drive should be *counted*.
- **Shape first:** a thermometer code in a chain is an up/down counter: UP shifts a full arrow in at the head, DOWN shifts an empty one in
  at the tail, nothing steps between ticks (no leak), full and empty saturate by themselves, the level is the mean arrow (no read-out school).
  Going backwards is an operation: the same points with the links' direction term negated (G -> -G) is exactly the strip seen end for end.
- **Failed:** the shelf relay + its mirror (level off by 13-17%): the relay's points sit in the upstream third of each slice, so its mirror is
  a different part that sags. A symmetrised point set (each point also at 1 - z) is an exact mirror but copies badly (0.1-0.6, flipped signs).
- **School:** one part both ways at once, shared state, target an exact shift register, warm start from the relay, the KEEP recipe (1x first).
  Write the field slices *before* the step, or every tick is an extra tick late and the loss sticks (.125 vs .034).
- **Result:** 3/3 seeds count within 2.5-4% at 1x-3x and at 24 slices; ½x fails. In the meadow the counted drives choose as well as the
  body's true numbers (21 boards, 256 fresh worlds each). Two no-training fixes mattered for the drives, not for the points: spike at half a
  tick pending (rounding), and a power-on calibration probe (read empty and full).
- **Lessons:** an integrator needs no leak if it is only stepped when something happens; a direction operation (G -> -G) is free but only
  works for a part trained for both directions; check the drive against the truth before judging it on the board (the board did not feel
  a halving of the drive error).

### 21. Plastic links: school the rule, not the weights (habituation, log 2026-12-09 15:39 and after)
- **Owner:** "We are still missing unifying the reading and writing like real neurons do." Every link only read; memory lived in separate pieces.
- **Shape first:** a link = frozen schooled weight x (1 + tanh s), with s written by the link's own traffic and fading back. The rule is five
  numbers shared by every link of a class (Hebbian, use, listener, write speed, forget speed). Put it where the memory belongs: for
  habituation, on the input links (one trace per sensor kind per point), so a tired link says *which* input tired it.
- **Two stacked schools:** startle (report any touch, no plasticity; 1,500 steps) -> frozen; then only the 5 rule numbers (600 steps).
  Joint training of part + rule gives the same (3/3), so stacking is free.
- **Control that taught:** adapting points (tired neurons) were schooled to nearly off (0/5); hand-set, they tire every kind and place at
  once, because points that rest above silence tire too. Memory in the neuron cannot be specific; memory in the link can.
- **Lessons:** when a skill is "remember something about this input", put the trace on that input's links and school the rule's constants;
  six runs found the same rule (depression + anti-Hebbian, recovery 52-62 ticks), a sign the rule is the task's, not the seed's.

### 22. The choice dial: a head on a ring instead of a gate school (decision volume, log 2026-12-09 15:36)
- **Owner:** "Could the head ribbon idea of the Turing machine help us with the decision making ... just be inspired by it" and
  "overlapping heads like clockwork and different waves controlling them".
- **Operation, no school:** the two-way relay (item 20) closed into a ring is a dial; its head (a half-ring domain) is turned one slice per
  tick either way and holds between ticks. Options are places on the dial, urges are arrows pulling the hand, the gates are where it points.
- **Failed first:** thin heads (1-3 slices) die on the ring within a few ticks: the TM's phantom/lost-head problem again. A half-ring head
  (two fronts, what the counter was schooled on) lives 1,000 random moves at 1x-3x.
- **Result:** 94% of the hand rule untuned, 97% with 6 urge strengths tuned by careful ES (ES gain within noise), above the trained gate
  cells; ½x worse (heads die). Two hands (a slow act hand following a fast want hand): worse in this meadow.
- **Lessons:** before schooling a selector, try a place: commitment can be a position that only moves when pushed; give a head the shape
  its part was schooled on (a domain, not a bump); a slow second hand only helps where the world pays for patience.

## Failures that teach (keep them in mind)

| What | Result | Why, as far as we know |
|---|---|---|
| Varied density from step 1 (medulla) | 0/7 | too hard at the start; curriculum fixes it |
| Flat multiplier cell | 0/3 | tanh units cannot make a product; a twist can |
| Averaged seek and leg cells | 0/9, 0/6 | cells lose precision under the rule; for KEEP a curriculum + 1×–3× worked in 2/3 (item 11) |
| KEEP averaged from step 1, ½×–3× | 0/9 ready (best 8/10 webs) | summed control 10/10: the mixed school costs precision (item 11) |
| Leg school | 1/6 ready | turning must run through links with no input gain; bar too easy |
| Live learning in the bug | no arm reaches the bar | biases cannot buy turning; whole-part steps unstable |
| Moiré eye for motion (space, time) | 0/3, 1/6 | the seed decides; no gain over a fixed lag |
| Chiasm crossing for handedness | 3/3 fail | symmetry must be in the shape (mirror pair) |
| Twist join on the tentacle skin | cells hold less, ES barely took | (LOG 16:29) |
| ES with σ 0.02 | 2/3 worse | σ larger than the part can bear |
| Loom cell on raw ring brightness | 0/3 | input nearly flat over the range that matters; adapt and amplify the sense |
| Wiring-gain ES with steps divided by the score spread (fly, v1) | worse on fresh worlds | noisy scores still made full-size steps; gains random-walked |
| Wiring gains for gusts, any method (fly, v1-v3) | nothing to find | a 5x5 grid on fixed worlds showed the hand-set gains were already best; grid first, ES second |
| Commit (latch with reset) cell | 0/3, 11 designs | holds a side forever, cannot let go; try a ring memory bit (item 13) |
| One end-to-end antenna cell | 0/2 | too many skills in one bar; split into mini schools (item 13) |
| Override as a product | 0/1 (0.17) | products again; the sum version passes 3/3 |
| One selector cell for two gates (decision) | 0/4 | one slice's arrow cannot hold two independent numbers near 1; one gate per cell works (item 16) |
| Gating chain of shelf parts at 1 tick per join | caught 0.8/day | 0.4 s lag in a fast steering loop; run the chain 8 sub-ticks per tick (item 16) |
| Relay pieces for follow-the-leader | 14.0 vs hand 17.2 | a delay is the wrong job; exact-rule controls showed a leak was needed (item 15) |
| FOLLOW cells trained alone, in a 16-joint body | 2/3 coil | gain above 1 grows down the chain; school it as a chain (item 15) |
| Thin heads (1-3 slices) on a closed two-way ring | die in 0-7 ticks (1 slice) | the part was schooled on runs (fronts), not bumps; a half-ring domain lives (item 22) |
| Plastic pull links on the dial (one tiredness rule for forage, flee, rest) | hand rule halves points; ES keeps "off" 3/3 | flee must never tire, and nothing in the meadow pays for leaving; needs a rule per option or a world with patches that run dry (log 2026-12-09 18:54) |
| Two-hand dial (slow act hand follows fast want hand) | 4.9-6.3 vs 6.8 | lag costs against a fast spider; nothing in the meadow pays for patience (item 22) |
| Shelf relay run backwards (its G-flipped mirror) as an up/down counter | level off 13-17% | the relay's points sit upstream in each slice, so its mirror is another part; school one part both ways (item 20) |
| GAP rings (4 designs), CHOOSE ring | 0/8 | no ring learns to pick one of several equal peaks (item 16) |
| Swapping in a part that wins alone (field wave chain in the fish) | no gain on fresh worlds (½x 18.9 vs 20.7) | the creature was limited by another part (the fins, thinned at ½x); a per-part density control (`FINM=1`) found it. Swap on fresh worlds, and find the limiting part first (log 2026-12-09 11:29) |
| Field fin cell, ES on the heading course | course bar 3/3, pond 1x 17-25 vs 28-29 food/min | the teacher stage matched the old fin in the pond; the ES judge (true heading fed every tick) did not test the eye's slower steer, and the field form let ES drift further (bend offset, steep steer). Judge ES in the world the part will live in (log 2026-12-09 13:52) |
| Field adders in the biped (gains tuned on the old adder) | ½x 95-100% up (from 19-71%), but 1x 5/105 falls vs 1/105 | a board's gains are tuned around one part's quirks; re-school the gains with the new part before judging it there |

### 21. Effort: find the knob with an oracle, then school only the memory (biped on slopes, log 2026-12-09 effort)
- **Owner:** "walking and other movements should have an effort training, for slopes and etc".
- **World first:** a slope is gravity turned by the slope (a planar walker can't tell the difference), a load is mass on the torso: no new
  terrain code. The baseline stalls at the foot of 3-6° ramps and runs away down 8°.
- **Find the knob before any school:** an oracle (constant offsets switched on only on the ramp) showed effort = *lean in and step shorter*;
  more asked speed and the ankle set point do nothing. Uphill and downhill need different strengths (two wirings, one level).
- **Failed:** effort from the speed shortfall alone (an integral): it builds up only once the walker has stalled, and a stalled gait is a
  second attractor that more lean does not leave; its gain school found no useful law. A gain school (ES) on the working law also did
  not beat the hand-picked start on selection worlds (6 worlds per generation is too noisy for 7 numbers): the start was kept.
- **What worked:** feed the felt slope forward (vestibular cue) plus the shortfall into one slow level E. The only *trained* thing is the
  memory: a unit-gain low-pass cell (field part, ½x-3x), schooled alone on levels with a gait ripple and random starts (2 min a seed).
  Its top came out compressed (.4 of .5): a one-number calibration probe restored the climb without retraining.
- **Control:** a shelf adder fed back into itself is a low-pass too (no training), and climbs as well on average, but its seeds disagree
  (one stalls at 6°): the trained cell is the steadier memory.
- **Lessons:** find which knob the body needs with an oracle before schooling anything; anticipation (a cue) beats correction (an error)
  when a failure has its own attractor; keep the trained part to the small thing that must be remembered.

### 17. Sleep probe and normalizer: recalibrate first, then make the fix a part (log 2026-12-09 07:59-10:10)

- **Asked:** adjust frozen parts for new bodies and densities without retraining (owner: "using eigen or other methods we developed").
- **Tried first, failed:** spectral-radius gain, per-point degree normalization, ring-mode read-out. All worse than plain averaging
  (3 parts x 3 seeds x 3 clouds). Averaged parts already learned the scatter of averaged clouds, so correcting the geometry undoes it.
- **Worked:** the *sleep probe* (owner's name): one gain per built copy, set offline so the part matches its own 1x answers (or its port's
  spec). The fly's eye arrow was only 0.8 long; the probe took the fly from 17.3-21.2 to 23.0-25.7 fruit at 1x-3x.
- **Then the fix became a part:** a normalizer cell [F, P, P] (unit arrow in a's direction), 3,000 steps, averaged, ½x-3x. It misses its
  RMSE bar in 6 of 6 starts (jumps and tiny arrows), yet in the fly it beats the probe in 9 of 9 cells (24.8-28.3 at 1x).
- **Lesson:** a calibration that works points at a missing part; and judge a part on the inputs it will really get. The school's
  random jumps set a bar the job never asks for.

### 13. Memory bit: an operation first, then a school for the write
- **Operation first** (`memory/latch.py`, log 2026-12-09): the shelf relay closed into a ring through one join already holds a bit, and a
  half-turn seam on the join makes it a clock of period 2(n + 1), at 4–32 slices and ½×–3× (2 of 5 averaged relays; nothing trained).
- **Composed write failed** (87–95%): feeding the join through the shelf override makes a set/reset latch of shelf parts, but a ring written
  at one join is a delay line; a write shorter than a lap leaves a packet going round. A bit needs the write to reach the whole ring.
- **School** (`memory/bitschool.py`): a write slice inside a ring of part slices; every slice shows the sign of the last write.
  Round 1 taught "0 before any write" as a third state: far slices stayed 0 (89–95%). Round 2 dropped it (95–99%). Round 3 from scratch
  with ½× in the mixture: 3 of 4 starts stuck at a constant output; continued at 1×–3× only: 98.5–99.5% at 1×, but quiet holds were perfect
  and **flickers** flipped the bit. Round 4 (60% flickers, up to .2): one lineage holds 3,000 ticks of flicker in every row at 1×–3×.
- **Lessons:** a ring's lap is its memory; to write a bit, reach every slice. Find where the last errors are (here: one-tick weak writes and
  flickers, not decay) before adding steps. Continue the best seed on the harder curriculum rather than restart; report the lineage.

### 18. Field parts: find the cause with controls, then change what a part *is* (log 2026-12-09 10:29-11:02)

- **Asked:** parts failed at ½x density (owner: "Scalability is the most fundamental thing for our project").
- **Controls first:** 13 ways to sample a cloud (`library/lowdens.py`). Two causes, neither a gain: (1) port rings that keep a random 8 of
  16 angles tilt the arrow (cells); (2) a part's 16 points are 16 different neurons, and ½x deleted half of them. Keeping 8 neurons at
  full or triple density fails as badly as ½x; copies (2x, 3x) work because nothing is lost.
- **Fix 1 (geometry, no training):** port rings are even at any density.
- **Fix 2 (what a part is):** a field part: place and drive are smooth functions of angle, sampled afresh by every cloud. Same school,
  same teacher. Adder and wave hold at ½x (3/3), relay 3/4; the free-point control in the same school sits between (the form matters).
- **Did not work:** seek (field form less precise; the port fix alone is its ½x fix); ¼x for any part.
- **Lesson:** when no scale fixes it, ask what is *missing*, and test identity and density separately (same count, fewer identities).

### 19. Gear: a trial school (the body is the teacher) and a ruler that lets go (log 2026-12-09, reverse)
- **Owner:** "train the bugs to understand the limitations on their bodies ... reversing should be a strategy ... No hand written rules unless to scaffold."
- **Operation first:** walking backwards is the legs' front-to-back mirror; the bend board already follows the tail; and the same steer turns
  the head the same way in both gears, so a three-point turn needs no rule. Only *when* to back up is new.
- **Teacher = trials, not a rule.** Every second the bug is copied; one copy goes on, six back up (2/4/6 s, straight or steering) then go on;
  the copy that reaches the food sooner (by > 1 s) labels the state. Round 0 driver: random back-up bouts; rounds 1-3: the cells drive (DAgger).
  The hand back-up rule was only a yardstick (14/24, 12/24 in crevice and wedge).
- **Failed:** squared error to ±1 (47-73% label accuracy, a seed stuck on "back"). Fixed by a loss on the sign (logistic), density 1 for
  1,500 steps, 1×-3× only (the KEEP recipe): 79-85%. **But in the body 3 of 4 seeds latched**: once backing they never stopped (the antenna
  commit's "can't let go"). Longer windows (6 s): still 2 of 4 latched. DAgger on the latching cells alone: not enough.
- **Fix by shape (owner: "the integrator research might be needed"):** a ruler. The shelf relay chain, ticked by the bug's own travel and fed
  its speed sense, carries the front of a change of direction down the chain; its mean arrow says how far it has backed. With it, seed 1:
  crevice 21/24, wedge 18/24, tight turns unslowed. Rate: 2 of 8 seeds beat the hand rule, 6 of 8 beat forward only, 2 of 8 still latch.
- **Lessons:** when no rule should teach, let the body try both ways from copies of itself; judge the cell in the body, not by label accuracy
  (.72 beat .85); a decision that must end needs a measure of how long it has lasted, and a travelling front on a relay chain is one.
- **Screen in the body, early and often (12-09 PM):** 12 short runs on training-side scenes rank seeds as the 192-run fresh test does and flag
  latching by step 1,000; a seed's snapshots swing in and out of latching, so screen every snapshot and keep the best clean one. Retraining
  on the toy's newer bend board did not beat the old cell there (best tie): scenes that all start cold teach a start-up program, not a reading.

## Testing a mirror seam

When two copies of a part should have opposite effects, draw each local frame and the frame in which their outputs meet. Mark the component that reverses on crossing the join. For BOLT, equal forward motor pulses add in translation and cancel in yaw. Each motor's effectiveness stays positive, and each socket can learn a different value. Crossing the terminals of one yaw connection gives the reversal while both sockets run the same update.

Hold the local rule, initial state and stimulus fixed. Compare a straight join, one mirror seam and two successive mirror seams. For a reflection, one crossing reverses the selected component and two restore it. Check the other components too. Then mirror the whole experiment, including the body's asymmetry and the sensor frame. Predict which measured signals reverse, which stay unchanged and which learned states exchange places. For BOLT, moving a weak motor to the opposite side should exchange the two learned responses and reverse the turn at every tick.

The [ribbon seam kit](ribbon/kit.py) tests this principle by moving joins around a spatial loop. A two-terminal socket can establish the same orientation law at a scalar port. A claim about spatial geometry needs a spatial realization and its own controls. If the mirrored body fails the test, inspect port orientation, timing and unmatched physical asymmetries before training a separate rule for each side.
