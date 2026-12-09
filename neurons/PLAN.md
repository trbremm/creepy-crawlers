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

## Rung 1: the chooser (`neurons/typed.py`, `neurons/chooser_school.py`)
Design, arms, bar and predictions: LOG 2026-12-09 10:32. Consumers if it works: spider gap pick (spider/), antenna commit (library/commit.py),
the decision volume's selector (decide/), the memory bit's set/reset source (memory/).

## Rules kept
Averaged links and mixed density (½x-3x), 3 seeds per arm, fresh test scenes, report every seed. No Game of Life.
