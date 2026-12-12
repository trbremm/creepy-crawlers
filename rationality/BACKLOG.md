# Rationality research backlog

Deferred until work on rationality begins. No active assignment.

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

The [relay scaling observation](../log/2026-12-12/1955-relay-depth-similarity-and-finite-zeta-weights.md) motivates the question. Similar first-arrival curves in a feedforward chain leave recurrence and later behavior open. See the [abstraction test](../SCHOOLS.md#how-to-abstract-a-problem-with-a-homomorphism) and [DrFrankenstein backlog](../volumes/DRF_BACKLOG.md).

Tested 12-12 as counting rather than as a curve ([log](../log/2026-12-12/2137-zeta-functions-as-compiler-tools-results-loop.md), `zeta/`, `docs/zeta/`): the shelf zeta adds nothing over counting; of the loop zetas only the dynamical zeta at 1 carries signal, about as much as spectral radius. The level-jump question above is still untested.

**Owner's original intent (12-12 21:45):** the zeta function was meant as a guide that lets the compiler design complexity on its own: find where a loop or recursion is worth replacing with a higher-level rule. "We probably didn't find the right abstraction level for it yet." The 12-12 tests checked zeta as a summary of existing boards, not as a guide while the compiler searches designs. That use stays untested until the compiler searches over designs. Related ideas on phase and modes are in the [research backlog, section 6](../BACKLOG.md#6-phase-modes-and-perpendicular-channels-owner-ideas-2026-12-12).
