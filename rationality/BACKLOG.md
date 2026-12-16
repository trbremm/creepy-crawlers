# Rationality research backlog

R1 and R2 remain research questions. [R3](#r3-which-differences-need-to-survive) breaks the committee's observations into small experiments for the [local queue](../LAB.md). [R4](#r4-what-space-can-a-distinction-support) collects open experiments on distinctions and space. No change to the research roadmap.

## R1. Can a volume discover a law and decide when to use it?

Newtonian orbital prediction is the motivating example. A compact state of masses, positions and velocities lets us predict selected features of planetary motion without tracking every detail of each planet. Could a creature discover a similarly useful rule for the volumes it depends on?

### Discover an executable abstraction

Let F advance the detailed state, A summarize it, and G advance the summary. For the same event u, test whether

    A(F(x, u)) ≈ G(A(x), u)

This is the homomorphism we want to approximate. Specify the observables, prediction horizon and acceptable error before fitting G. Look for two histories that A merges into the same state but that respond differently to the same next event. Save the pair. It tells us what the summary forgot.

### Predict when to jump a level

The conjecture is that a zeta function could reveal a bottleneck in looping or recursion where a higher-level rule becomes worth using. Define what counts as a loop, what accumulates, and how to measure it on a finite run. Derive a prediction before measuring the crossover. A divergent series alone cannot establish that a useful abstraction exists.

1. Start with a recurrent volume. Vary recursion depth and feedback strength independently. Record computation, memory and prediction error.
2. Compare detailed execution with a learned summary, including the cost of constructing and updating it. Find where the summary first saves work while meeting the same prediction tolerance.
3. On fresh configurations, compare the zeta-based prediction of that crossover with simple depth and measured-cost baselines. If it adds no predictive value, keep the useful summary and drop the proposed trigger.
4. Test whether a creature can choose between levels to predict the consequences of an action. Check which choices change when the summary misses a relevant distinction.

The [relay scaling observation](../log/2026-12-12/1955-relay-depth-similarity-and-finite-zeta-weights.md) motivates the question. Similar first-arrival curves in a feedforward chain leave recurrence and later behavior open. See the [abstraction test](../SCHOOLS.md#how-to-abstract-a-problem-with-a-homomorphism) and [DrFrankenstein backlog](../volumes/BACKLOG.md).

## R2. Can a creature learn when to expect the consequences of its own actions?

Deferred pending groundwork. After a reach, when does "no contact yet" become "I expected to feel something by now"?

First trace one repeatable action from motor command through actual movement to sensory feedback on a common clock. Measure how much each delay varies and check whether the nervous system retains a trace of the action long enough to connect it to the outcome.

Then vary when the creature acts and occasionally omit the expected contact. If it learns the delay from its own action, the moment it registers missing contact should shift with the action. If that moment stays fixed in the trial or survives shuffling the action times in replay, a familiar rhythm could explain it. Timing alone would leave causal attribution open.

## R3. Which differences need to survive?

Start with **one pair and one event**. Two histories can give the same answer now. Do they still agree after the same wait, flash, turn or pause? Use R1 on that operation before naming a new school. The [committee notebook](morning-lab.html) supplies examples to break proposed summaries. Reserve different timings, viewpoints and starts before qualifying anything.

| First operation | Consumer | What it must keep apart |
|---|---|---|
| [Ask about one event](#cog-next-event) | [Notice an omission](#cog-missing-event) | Same evidence now, different expected next beat |
| [Re-express an old direction](#cog-turn) | [Route a new observation](#cog-source) | I turned, or the source changed |
| [Measure change](#cog-change) and [measure motion](#cog-motion) | [Test progress](#cog-progress) | I coasted, or something else moved |
| [Find a revealing viewpoint](#cog-viewpoint) | [Choose whether to look](#cog-look) | Two sources overlap, or one source is enough |

Use the native clocks. The fly samples every 1 ms and the pillbug every 20 ms. Record when a signal was captured, when it became available and when its consumer first read it. Test cold start, steady operation and restart. [BOLT's delayed samples](../log/2026-12-13/0824-bolt-timestamp-filtering-and-clean-brake.md) and [an early adder read](../log/2026-12-13/0832-fly-join-reads-the-startup-state-before-the.md) show how easily a timing error can masquerade as missing information.

### cog-next-event

**Isolated reader.** Given a stored history and a proposed delay in ms, read the strength in [0,1] that a pulse would receive. Leave the actual history untouched. Use [the frozen register and adjacent pairs](../fly/rhythm_handoff/school/README.md) and [copied-reader reference](../cog/when_imagined.cjs). Try summarizing by the current strength alone, then by ordered gaps and age. Advance both summaries by waiting and appending the same event.

The [opposite phases](../log/2026-12-13/0229-opposite-beats-disappear-at-the-rhythm-fly.md) break the first summary. Require the candidate to reproduce the reference's quiet and strong decisions on the legal ranges (≤.2 and ≥.8), preserve later real outputs and report intermediate replies separately. Map equal gaps around [100 ms](../log/2026-12-13/0820-live-rhythm-fly-follows-a-stolen-beat-and.md) and restart after long silence. Keep an unexpected acceptance visible. The original task left that gap unspecified.

### cog-missing-event

**Needs cog-next-event.** Predict whether a particular event is overdue from the expected window, elapsed time and valid observation coverage. Give the consumer separate states for pending, missed and unknown. Compare a true omission, a blocked sample and a late pulse. Check that the first missed indication moves with the preceding phase, clears on recovery and stays absent while the event could still legally arrive. Score false alarms and delay against a fixed timer. If the [broad windows](../log/2026-12-13/0230-a-hypothetical-flash-reveals-two-different.md) cannot set a deadline, hand back the overlap. Keep the existing food gate unchanged. R2 still needs an action as its anchor.

### cog-turn

**Geometry first.** Old local unit bearing and sensed signed rotation since capture → expected local bearing of a stationary distant source. Start with pure turns. Use [the bearing reader](../fly/rhythm_handoff/bearing/README.md) and the [fly's angular rate](../fly/fly.py). Compare measured rotation with zero, shuffled turns and an exact observer reference on the [identical retinal movies](../log/2026-12-13/0230-the-same-retinal-movie-when-the-fly-turns.md). Score circular error before the next flash. Start with the half-column tolerance of 15° and report where drift exceeds it.

Mirror the turn and lateral component together. Forward component, length and match strength stay invariant. Check straight wiring, one seam, two seams and swapped sides. A scent gradient provides a second directional input even when [central scent barely changes](../log/2026-12-13/0230-a-turn-the-pillbug-can-steer-by-and-fail-to-mark.md). Test translation separately. A turn alone cannot correct parallax.

### cog-source

**Needs cog-turn.** At each real flash, compare the corrected direction with the incoming one. Route the event to a compatible history or leave it unresolved. Freeze the cadence reader. Compare a single shared register, registers fixed to retinal columns and the proposed join. Test a new lamp, a returning lamp after a head turn and [two individually unconvincing trains](../log/2026-12-13/0230-a-stranger-inherits-the-flies-steering-on-its.md). Check which history was updated before checking the steering arrow.

Require a separated stranger to start with its isolated response and a returning source to keep its own response. On a shared ray preserve ambiguity. Lamp IDs belong only to scoring. If both histories decay during a turn, test retention before revising the match.

### cog-change

**Fixed replay.** One local sample stream → signed recent change and the time it became readable. Try [the tentacle's two frozen strips](../cog/change_pair.py) against a single delayed sample. Match endpoints and vary direction, flat level and drift. [Zero gave the wrong sign on some starts](../log/2026-12-13/0219-tentacle-strips-hear-the-difference-before-the.md). Any baseline must be available before the event. Report sign, flat false positives and first usable tick through the pillbug's five-tick decision delay. Repeat with a tentacle signal at its native scale. Hand back the operating range and failed pairs.

### cog-motion

**Body trace.** Command and available self-motion signals → motion along the sensed direction over a sampled interval, with units and uncertainty. Compare the same 300 ms cut while walking and rolling. [Rollers coasted 11–12 cm](../log/2026-12-13/0230-a-resting-motor-still-smells-progress-as-the.md). Start with the shell speed input and ask what a reversal loses. Keep true position and simulator velocity for scoring. If speed alone merges opposite motion, identify the missing directional sense before proposing a school. A stopped motor is an inadequate proxy.

### cog-progress

**Needs cog-change and cog-motion.** Compare expected and observed sensory improvement during a pause. Use [the replay rig](../pillbug/agency.mjs) with the pause at the original instant and shifted, plus a coasting body. Match initial level and direction where possible. Separate residuals on the shifted cases, preserve ambiguity on identical streams and measure what is lost when motion is shuffled. Keep the pause schedule outside the animal. This tests access to a discrepancy. To investigate agency later, vary who chooses the pause and whether its answer changes pursuit at matched cost.

### cog-viewpoint

**Independent geometry screen.** Two lights at different depths on one ray → change in angular separation after one feasible sideways displacement. Borrow the [hopper's peering operation](../hopper/hopper.py), measure reachable displacement in the [flight body](../docs/fly/rhythm-world.js), then replay fixed poses through the actual twelve-column eyes. Compare zero displacement, pure yaw, both lateral signs and equal depths. Match flash phase. Report the first displacement where the measured directions separate beyond their combined error before the next useful beat. If none fits the body and clock, keep the bound and leave active looking blocked.

### cog-look

**Needs cog-source and cog-viewpoint.** First prescribe the sideways movement and see whether the source join retains the useful history through translation. If it fails, isolate that join. If it works, vary hunger, ambiguity and the cost of looking. A mini school may supply an urge to get a better view. The body chooses the side. Neither true identity nor the scheduler supplies the urge.

In live flight compare already separated and overlapping sources, equal-cost shuffled movements and a scrambled reply after the same movement. Require selective looking when the answer can matter, better pursuit of the source that earned the rhythm and loss of that benefit with a scrambled answer. Score source choice separately from contact with either lamp. Save a trajectory where the cheaper reflex wins. This is a proposed test of active sensing. It does not depend on solving omission timing or pillbug agency first.

For each handoff save the smallest failing pair, source and readout, units, observed lag, all starts, reproduction command and the remaining limit. Keep exact observer controls out of the running creature. Apply [the full evidence rules](../SCHOOLS.md) before promoting a part. Queue dependencies describe needed capabilities. A negative probe can settle a question while leaving its consumer blocked.

## R4. What space can a distinction support?

[First probe](../log/2026-12-13/1354-can-we-find-a-space-from-distinctions-alone.md). The following are deferred explorations. Each can start independently unless a dependency is stated.

- **Tossed rods.** Drop identical unmarked rods and give a reader only their contacts. Shuffle contacts while preserving how many each rod has. Can a pulse find a loop or persist longer in the original? Keep the geometry used to toss them separate from what the reader receives.
- **Points from sameness.** Treat rotations of each [ring word](../log/2026-12-13/1334-space-through-a-single-wire-and-back.md) as one point. Flip a specified cell versus any cell. When do two versions of the same point lead to different next points?
- **Directions before flow.** Give an agent a road with two possible exits and release a single pulse. Swap the ends, then remove the mark that distinguishes them. What minimum asymmetry lets the agent choose consistently? Keep the available choices separate from actual traffic.
- **Grow a space.** Start with same, different and related. Change one relationship at a time with no target layout. Track when paths, surfaces or independent moves first become predictable. Compare against random rewiring with the same neighbour counts.
- **Learn where to look.** Can a [moving detector](../volumes/observer_computation.py) learn which way to move from occasional reward? Test the two-light cases where the answers disagree. Compare a detector that copies with one that intercepts its sample.
- **Memory between waves.** Replace [whole-ring comparison](../volumes/relational_wave_memory.py) with local coincidence. Can it recover odd versus even spacing after opposite kicks? Remove the shared start signal, then try a landmark and measure the lost message capacity.
- **Time as a join.** Try different mirror centres on successive [time faces](../volumes/time_gluing.py). Measure drift of an unbiased pulse. Compare a longer path with a folded delay at matched sample counts and separately count cells, ticks and activity.
- **Change representation.** Follow a travelling pattern in a moving frame and in its frequency components. Test whether a stationary beat pattern retains the order of two inputs. Change the frame while carrying the detector with it.
- **Learn the geometry.** Compare changing a few connections or distances with changing the same number of weights. Test a new route after blocking a path. Separately compare predictions from one route and from combining several possible histories.
