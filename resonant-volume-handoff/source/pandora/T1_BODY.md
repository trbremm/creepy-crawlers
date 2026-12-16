> Local edition, 15 December 2026. Outside paths are plain citations. Administrative footer omitted where applicable.

# How Pandora could learn what T1 can do

**Plan · 14 December 2026** · [Pipeline](PIPELINE.md) · Rule (original reference `CREATURES.md#division-of-responsibility`)

The first want is exploration. For this body, start with a smaller
question. **When I try the same thing again, what do I expect to feel,
and how certain am I?** A useful answer must change when the body changes.
The first evidence of knowing is a forecast that guides a later choice.

## Start with the actual body

| Available evidence | What it can support | Limit |
|---|---|---|
| Saved sessions 7–8 | Stationary light and a short powered movement | One excursion is insufficient to identify a cause. |
| Sessions 9–11 | Two longer rolls and an intervening reorientation | Recorded peak travel differs from external position. The owner's rough return estimate has no measured ground truth. |
| [Sessions 12–18](../log/2026-12-14/first-body.md) | Five rolls, two waits, 336 samples. The seventh decision changed when progress was removed. | Earlier forecasts, memory and ranking were supplied by JavaScript. The volumetric relay ran in preparation. This is the comparison. |
| Light trials (original reference `../log/2026-12-14/t1-light-prediction.md`) | Virtual repeats, shadows, pushes, blocked commands, identical readings from two causes | Overall prediction missed its target. Some causes cannot be identified from these channels. |
| Original BOLT (original reference `../sphero/KNOCK.md`) | Frozen pilot with its own 50 Hz requirement | Preserve the timing hold. Never substitute repeated frames or the slower exploration host. |

Use the simulated BOLT card as a list of claims to check. T1's exploration
recordings have roughly 100 ms between packets. Use each timestamp.
The original pilot and a 20 ms simulator are different configurations.
Never invent a shared room heading across reconnects. A device heading
is relative. Body orientation, compass bearing and position have different
meanings. Preserve invalid, late and absent samples separately from zero.

## Mendel's job

Extend the existing bank (original reference `../mendel/README.md`) in small steps. Pandora
owns the request. The hive translates it and supplies tools. Mendel
owns genotype operations. The independent evaluator decides whether
the evidence passes a predefined test. The owner retains deployment
and promotion authority.

1. **Read and compare.** Add a reader for one actual developmental
   dialect. Keep the original file, dialect, version, canonical recipe
   identity, concrete build, parent evidence, seed, compiler, state
   layout and observed effects separate. Preserve silent and failed variants.
   Check round trips before generating anything.
2. **Represent T1 honestly.** Reuse the registry, CUE and language ladder
   identified in the survey (original reference `../log/2026-12-14/pandora-pipeline.md`).
   Record the smallest missing distinction for rolling. Never map a ball
   to legs or a body wave to pass validation. Keep unsupported facts in
   `cannot_say`. Changing a measured delay must affect its receiver.
   A field stored only for round trips gets no behavioural credit.
3. **Write a candidate.** Accept a typed request for a missing effect,
   allowed vocabulary, parent, protected functions and budget. Return
   candidate data, change list, predicted consequence, invariants and
   any unexpressed requirement. Begin with a single legal variation.
   Test paired edits when two silent changes might interact. Add graft,
   crossover and pruning only after verifying compatible ports and lineage.
4. **Independently grow and read back.** Validate the correct dialect.
   The existing CUE definition `#Genome` covers pulse rings. It cannot
   certify an entire T1 brain. Use the existing field compiler where
   compatible. If a reader or runtime is missing, return its port as a
   need. Keep plans, references and admitted brains distinct.
5. **Keep the individual.** Archive the parent, proposed child and
   results separately. Restore the parent's exact state on failure.
   Before admitting a state migration, compare learned predictions before
   and after it and preserve an untouched rollback checkpoint.

## First experiment

**Question.** Can a volume remember whether a delivered roll produced
travel after current speed has returned to zero?

**Prediction.** After a successful versus a blocked roll, two identical
quiet intervals leave different expectations for a repeated command.
A rival is that current locator coordinates, a host label, elapsed time
or a fixed bias reveal the answer. A different final field image alone
is insufficient. The next prediction must use the difference.

- Start with a pair of replay histories in body-relative units. Match
  motor requests and deliveries, timestamps and final resting observations.
  Feed local displacement increments, so a final absolute coordinate cannot
  give away the history. Remove room IDs, outcome labels and sentence text.
  Use simulated blocked trials, never claim they occurred on the floor.
- Use the existing ring memory (original reference `../memory/latch.py`) and
  plastic links (original reference `../neurons/plastic.py`) as separate candidates.
  Check whether [FieldRunner](../volumes/portable.py) can express the
  required write, hold, read and adaptation. A recurrent state alone does
  not demonstrate plasticity. Expose a missing kernel before training.
- Ask for a prediction of displacement before revealing the next outcome.
  Hold surface conditions stable within each pair, then switch them
  unexpectedly. Include a withheld command, passive shove and normal wait.
  Distinguish an attempted move, an allowed move and an experienced move.
- Compare with persistence, the same field reset between trials, a
  fixed response, the earlier scripted reference where applicable and
  a shuffled action history. Cut and restore only the proposed memory.
  Exchange the action index with values held fixed and then change the
  value at the same index. Preserve light, timing and motor readouts
  unrelated to the intervention.
- **Proposed first screen.** Freeze three developmental seeds and 24
  fresh paired histories per seed before inspecting results. Require
  the correct ordering in at least 20 of 24 pairs per seed, lower mean
  displacement error than persistence and the reset control, loss of the
  advantage on a memory cut and recovery on restoration. Require every
  resumed prediction to match within a tolerance set before the run.
  Report every seed. No physical release follows from passing this screen.

## From one consequence to a body model

| Stage | What the volume must learn | Test that could disprove it |
|---|---|---|
| 1 · Agency | Whether an intention led to a delivered command and then to movement | A veto, passive push and blocked roll produce different histories. A learner that equates motor intent with travel fails. |
| 2 · Reach | Direction, likely range, stopping distance and uncertainty for an action in the current condition | Change friction or exchange actuator channels without supplying an answer label. Measure how forecasts recover and whether uncertainty rises first. |
| 3 · Orientation and contact | Which combinations of odometry, orientation, impacts and light constrain pose | Check a compass against independent bearings before use. Validate impact sensing against labelled saved or simulated events. Drop each channel and introduce drift. Never create collisions to generate labels. |
| 4 · Curiosity | Which observation would improve a prediction | Compare noise, a regular effect and a room where waiting is informative. Move the effect to another action. Measure forecast improvement on fresh outcomes as well as action counts. |
| 5 · Motor ownership | Choose and execute through the live volume, including the first choice | Remove the hive, external predictor, ranker and cached drive table. Reverse a spatial join and verify the corresponding effect. Check the same intervention reaches the body in a closed-loop twin. |
| 6 · Limits and help | Detect a repeated failure, retain it and report what evidence is missing | Give indistinguishable histories. Credit uncertainty, then a useful distinguishing observation if one exists. Compare a gap emitted by the brain with a report generated solely by the evaluator. |
| 7 · Growth | Improve a missing capability while preserving learned ones | Feed one gap through Pandora, the hive, Mendel and independent tests. Compare parent and child on new rooms, restart and earlier tasks. Revert on regression. |

Keep the exploratory heading controller as a reference. Direct wheel
control and any onboard stabilisation must be identified separately.
The host owns safety and may stop or refuse. It cannot pick an alternative
action. Verify delivery timing, actual stop, battery, clearance and the
specific approved trial before each physical release. The first proposed
hardware step is passive observation with predictions logged and motors
off. A separate supervised roll can follow independent review.

## What the owner should be able to inspect

For any decision, show the want, the prior prediction, what was requested,
what actually reached the motors, what T1 sensed, which field changed,
the resulting forecast and what remains uncertain. Offer a recorded replay
with one supplier removed. Keep inferred causes visibly distinct from
measured values. Never let a display control arm T1.
