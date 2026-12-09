# Neuron types for the volume primitive (plan, 2026-12-09)

Owner, 12-09 10:27: "Yes" to testing neuron types borrowed from neurology, in one place before touching the shelf. 10:28: "They don't need
to replace everything but since our goal is designed emergent intelligence they can be great tools."

## Idea
Every point today is the same kind: a leaky tanh unit whose links come from its listener curve and distance. Brains use a few kinds of
neuron, each with a fixed role. Here a part may **tag** some of its points with a type. Tags are part of the layout (like a slice's place
in a strip); the school still learns places, curves and gains. Untyped points stay the default; a type is kept only where it earns its place
(beats the untyped part on fresh tests, seeds and densities).

Types to try, in this order:
1. **Inhibitory (sign)**: non-negative rate, sends only non-positive links (Dale's law); reach local (the kernel) or ring-wide pool
   (a mean, so density- and size-safe). First test: the chooser (winner-take-all), the skill no school has made.
2. **Slow / fast (time constant)**: a per-type leak. Slow inhibition for hysteresis (holding); slow excitation for integrators.
3. **Adapting**: a rate that tires (a second slow variable subtracts) for novelty and release without a reset input.
4. **Pacemaker**: a point with its own rhythm (instead of a clock made by a ring), for comparison with the clock-by-operation.
5. **Modulatory**: a point whose rate multiplies the gain of its neighbours (drives, attention; for the decision volume).
6. **Plastic links** (owner 12-09 14:34, "unifying the reading and writing like real neurons do"): not a point type but a link type. w_eff = w (1 + tanh s);
   s <- (1 - lam) s + eta (a pre post + b pre + c post), five constants schooled, the fast weight frozen. `neurons/plastic.py`.

## Rung 1: the chooser (`neurons/typed.py`, `neurons/chooser_school.py`)
Design, arms, bar and predictions: LOG 2026-12-09 10:32. Consumers if it works: spider gap pick (spider/), antenna commit (library/commit.py),
the decision volume's selector (decide/), the memory bit's set/reset source (memory/).

## Rules kept
Averaged links and mixed density (½x-3x), 3 seeds per arm, fresh test scenes, report every seed. No Game of Life.

## Rung 2: habituation with plastic links (`neurons/plastic.py`, `neurons/habit_school.py`; site `docs/habit/`)
Design and predictions: LOG 2026-12-09 15:39. Startle school (report any touch, 2 kinds) -> frozen; rule school (5 numbers on the input links).
Result: 6/6 runs pass every probe (stacked 3/3, joint 3/3), ½x-3x, N 12-24; learned rule = depression + anti-Hebbian, recovery 52-62 ticks.
Control: adapting points (neuron fatigue) 0/5 schooled; hand-set fatigue tires every kind and place at once. Next: links between points
(`RecTrace`): association (rung 5), the "tired of this action" switch (library/twoway.py), a head that marks where it has been; sensitisation.

## Next jobs for plastic links (pass of 2026-12-09 18:51, after PRs 98, 102, 103)
Shelf parts that other threads can drop in come first.
1. **Trail ring (place tiredness).** Input: where the head/body is, as a bump on a ring (any width: a coarse place code); output per
   column: how tired that place is (built while the head sits there, fading with time). Schooled by consequences like habit_world
   (a forager that pays for revisiting). Users: reversing (failing again at the same spot -> longer back-up; PR 103 found the old ring
   built up too slowly because the heading drifts, so train with wide and drifting bumps), decision dial (PR 98: tiredness where the head
   sits). A shelf part with a one-call runtime (`step(place_angle, width) -> tiredness per column`).
2. **Head that marks where it has been** (RecTrace on the ring's recurrent links): a bump that is pushed off tired places, so it
   alternates and explores without a hand rule. For the decision dial and a TM-like head.
3. **Association (backlog rung 5).** Cue then food: Hebbian links from a cue channel to a food/approach channel, rule schooled by
   consequences (worlds where a cue predicts food vs where it does not; the rule should learn only in the first).

### Revision (owner 2026-12-09 19:39: "those will need to be stacked at different levels of the movements and behaviors, not just at the central controller")
Job 0, before the trail ring: **plastic links as a wrapper for any shelf part**, not only the touch ring. `plastic.attach(part, rule,
links='input'|'all')` for the strips the shelf uses (port.Strip / density.DenseStrip / fieldpart.CloudStrip), so habituation and tiredness
can sit inside a reflex, a leg or muscle cell, a steering part and the choice dial alike. Each level keeps its own five constants, schooled
by consequences at that level's time scale (a reflex in ticks, a gait in strides, steering in seconds, choice in bouts). First tests, one
per level, each in its own small world: reflex (touch withdrawal, done: habit ring), muscle/gait (a leg cell whose drive tires with use, so
the gait shifts load between legs), steering (a steer part that stops following a lure that never pays), choice (the dial, PR 98/109).
The trail ring (job 1) then becomes one instance of the wrapper.
