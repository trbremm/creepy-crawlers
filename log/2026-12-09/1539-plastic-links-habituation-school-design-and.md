## 2026-12-09 15:39 — Plastic links: habituation school (design and predictions)


Thread "Unify reading and writing in links" (owner 15:34: "We are still missing unifying the reading and writing like real neurons do"; "Yes"
to a neuron-level tool tested first on habituation, cognition backlog rung 2).

**Idea.** A link reads and writes in one act: w_eff = w (1 + tanh s). w is the fast, schooled, frozen weight; s is a slow trace that the
link's own traffic writes and that fades back: s <- (1 - lam) s + eta (a pre post + b pre + c post). The rule is five numbers shared by every
link of a class, and they are SCHOOLED (backprop through the episode), not hand-set. Code: `neurons/plastic.py` (Rule, PlasticRing on the
TypedRing / eye ring, RecTrace for recurrent links later, Adapt = adapting points as the control).

**School** (`neurons/habit_school.py`). Ring of N columns, 2 sensor channels (two kinds of touch). Stream of 3-tick pulses of 2-3 stimuli
(kind, place), sometimes a 40-80 tick rest. Teacher: per (kind, place) count n (+1 per pulse, fading exp(-dt/50)); target bump height
exp(-n/2). Stages that compound:
1. `startle`: part learns to report any touch (height 1), no plasticity. Frozen.
2. `rule`: startle part frozen, ARM=links (5 numbers on the input links) vs ARM=adapt (3 numbers, neuron fatigue) vs ARM=none.
3. `joint`: part + link rule from scratch, to see what stacking costs.
Density 0.5-3x with jitter after a 1x curriculum, N 12/16 in training. 3 seeds per arm.

**Probe (fixed, fresh angles, N 12/16/24, m ½/1/2/3):** S0 x10 (gap 6), other kind same place, same kind other place, S0 again, rest 80, S0.
Bar: tenth/first <= 0.35, other kind >= 0.7, other place >= 0.7, after rest >= 0.6, first response >= 0.5.

**Predictions.** links: passes all five at every density (input traces are per link and multiply averaged weights), the learned rule comes out
mostly use-dependent depression (b < 0) with recovery ~50 ticks. adapt: decrement, other place and rest pass, but OTHER KIND FAILS
(~ same as the habituated response), because fatigue tires the neuron, not the link. none: no decrement (tenth ~1). joint: about the same as
stacked, maybe less exact at ½x.
