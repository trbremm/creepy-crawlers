# Can BOLT grow a memory without losing an old skill?

**Handoff for the next researcher.** Start with one extra lamp, one new degree of freedom and one frozen BOLT. The first deliverable is a replay where we can watch a new control start neutral, specialize and face the old room again. Save the first surprising failure too.

[Play the current mood](https://trbremm.github.io/creepy-crawlers/bolt/light-loop.html?mood=1) · [Claim the research item](../debt/research/2026-12-12-bolt-learned-growth-and-changing-lamp-errors.md) · [Original experiment](../log/2026-12-12/2050-can-a-pascal-memory-grow-without-changing-the.md)

## Start here

> Act as a RESEARCHER for Pascal memory growth in the BOLT light replay. Follow sphero/PLAN_pascal_growth.md through the first specialization comparison. Hold growth timing fixed. Return the first changed decision, the effect on extra-lamp errors, retention on old routes and the equal-budget control. Stop and report if growth adds no useful capability. Leave the live controller unchanged.

Sync with main, read [AGENTS.md](../AGENTS.md) and [RESEARCHER.md](../RESEARCHER.md), run `python debt/show.py`, then claim the item if available. Use a fresh branch. From the repository root run

```sh
node sphero/check-pascal-growth.mjs
node sphero/check-policy-ports.mjs
node sphero/check-mood-policy.mjs --fresh
```

The last command reproduces an **existing** qualification set. Reserve different rooms for new claims. The [school](school-mood-policy.py) rewrites the frozen weights when run. Load the checked-in checkpoints for this experiment.

## What we have

Reproduced on `4006d588`. [The probe](check-pascal-growth.mjs) uses seed 81, rooms 9120–9127, four scenes and a supplied split at sample 150. It compares search action and returned address on 151 subsequent samples per route, including the split sample.

| Change at the split | Changed decisions out of 4,832 | Largest vote difference |
| --- | ---: | ---: |
| Duplicate the last control | 282 | 0.830 |
| Pascal split | 0 | 7.8 × 10⁻¹⁶ |

These are repeated observations on 32 simulated routes. The check covers the policy before the final trust controller. It says nothing yet about preservation **after learning**, autonomous growth, additional event storage or a physical robot.

The [previous comparison](results/mood-policy-fresh.txt) gives us a reason to try. With an extra lamp, the first learned policy made five corrections to places over 40 cm away, versus three for the scripted policy. Both had the same median error. A rare bad correction can hide inside a good median.

## Where to make the cut

- [Scratch memory](../docs/bolt/mood-memory.js) keeps eight search probes and up to 48 proposed addresses. A probe is a search event. Resting takes time without adding a probe.
- [Policy](../docs/bolt/mood-policy.js) reads pooled history twice. The router chooses familiar, investigate or rest. Admission decides whether a proposed place reaches [trust](../docs/bolt/light-trust.js). **Start with admission only.** Keep routing, both search experts, travel phases, survey and pose gains frozen. Give the two reads separate hooks in the experiment. The original probe changes both.
- [Replay](../docs/bolt/light-loop.js) supplies the measured inputs and scores pose. Scene, true position, future readings and lamp controls stay with the simulator or teacher. Pair all arms on identical histories. Then rerun the complete estimator with each arm carrying its own state.

The four controls are vectors summarizing the most recent 1, 2, 4 and 8 events. For four old controls P₀…P₃, form five new ones. Copy the endpoints. For each interior index i from 1 to 3 use

```text
Qᵢ = (i / 4) Pᵢ₋₁ + (1 − i / 4) Pᵢ
```

At the current halfway blend, weights change from (1, 3, 3, 1)/8 to (1, 4, 6, 4, 1)/16. The same vector reaches the consumer. Today the probe recomputes Q from P on every read. To specialize, **store a separate trainable change**. Otherwise the next read erases it.

## First evening — can the new control earn its keep?

1. **Find a repeatable miss.** Replay several circuits with an extra lamp, interleaved with the original lighting. Use `extra` for a temporary change and `permanent` for a persistent one. Record the first distant correction, the candidate and the preceding probes. Count opportunities before tuning. If misses are too rare, extend the paired runs and keep the original cases.
2. **Split in shadow.** At the supplied sample, add a zero-initialized local correction Δ to Q₂. Start with a small linear readout of available phase disagreement and light residuals. Specify its inputs, units and parameter count. Change only Δ. Check for zero changed actions and addresses, vote drift below 1e-10, identical trust decisions and matching pose before the first update. Include a split while resting. Preserve the pre-split weights and memory state.
3. **Teach on development routes.** First test whether the signal is learnable using the existing distance labels offline. Use separate visits for fitting and evaluation. Allow the learner to reject a misleading candidate. Record missed good corrections too. Turning everything down is a failed solution. No true-distance labels enter the deployed readout.
4. **Try to disprove the growth story.** Run the original frozen policy, the untouched split, the specialized split and a fixed-size adapter with the same observations, parameters, updates and compute allowance. At a fixed halfway blend, adding Δ to Q₂ is exactly adding 6Δ/16 to the pooled vector. Implement this direct control and check parity. A tie shows useful adaptation at most. To test a structural advantage next, try context-dependent blend positions or independently writable branches and give the control the same context.
5. **Return home.** Replay old → changed → old lighting without resetting the learned change. Repeat with the order reversed. Compare against a copy that never learned. Save a trace of the first new error or the first avoided mistake, including which stage caused it. Disable Δ and replay from the same checkpoint to verify recovery.

Before fitting, log the prediction, seed ranges, budget and acceptance criteria with `python log/new.py`. Suggested starting bar for a useful adaptation across all three frozen starts (81–83) is fewer distant extra-lamp corrections, improved or equal extra-lamp median error, no new corrections in darkness or uniform light, and at most 2 cm regression per familiar condition. Report actual differences even if a bar fails. Zero baseline errors cannot show a reduction. Keep discovery cases separate from untouched qualification rooms.

## Only then — can BOLT decide to grow?

Give a shadow learner a short record of **unexplained, recurring disagreement**. Candidate inputs include changes in predicted versus observed brightness, conflict between travel phases, and repeated nomination followed by rejection. Compare a lasting new lamp with a single flicker, a cloud, darkness and a pace change. An empty search may mean poor visibility or a resting mood. A growth trigger must distinguish those cases.

- Compare never grow, a supplied split, a random split matched for frequency and a learned grow-or-wait decision. Charge for the added state, writes and searches. Permit one split per run initially so costs stay interpretable.
- Train the decision from the measured benefit of splitting versus waiting on paired development continuations. At inference it sees only the prefix. For online specialization try predicting the next readings from the current history. Score against later observations only after they arrive. Keep this claim separate from the teacher-assisted experiment.
- Freeze a newly useful control and repeat on another change. Track return to old skills, number of active controls and cost per useful correction. If growth becomes a response to noise, keep the old policy and investigate the first unnecessary split. Test hibernation or merging only once there is something worth keeping.

## Evidence to hand back

Report per seed and condition, including failures. Count growth events, accepted and distant corrections, rejected good candidates, median and tail position error, scans, memory bytes and elapsed time. Include half and full light rate with the same inertial stream and an isolated six-versus-twelve sample check for each new trained port. Test the original skill before the split, immediately after, after learning and on return. A prescribed replay cannot establish behavior where movement changes the next sensation.

Keep raw results under `sphero/results/`. Link the prediction, commands, checkpoints, `made_of` tags and first changed sample. If a capability passes, expose a replay with controls for split, learn, return and rollback. Record what supplied each choice. Update the debt thread with the result or release it with the next unresolved question. Coordinate physical work through the [existing floor-trial item](../debt/research/2026-12-12-bolt-real-floor-trials.md).
