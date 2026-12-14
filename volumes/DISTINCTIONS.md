# What can the observer distinguish?

A pulse just below 0.3 fades to zero. A pulse just above it grows to 0.8. The same circuit has a third resting place at -0.8. Can a reader tell all three apart?

Run from the root with NumPy and SymPy available (tested with 2.5.4 and 1.13.1). Only the optional analysis needs them. Use a new file for each export.

    python -m volumes predict volumes/examples/three_resting_states.json volumes/observers/three_observer.json
    python -m volumes predict volumes/examples/smooth_memory.json volumes/observers/smooth_observer.json

In a copy of the [observer](observers/three_observer.json), change "signed" to "power" and run the first command with that file. Squaring the signal hides its sign. The [board](examples/three_resting_states.json) still has three attracting states, but the output can now distinguish only two. The predictor uses the compiled operations and declared inputs. It never advances the circuit or reads its expected answers.

## Two clocks

* **Settling** gives the first tick inside the closed radius around the eventual output, staying there. A pulse sets the state at tick zero. For 0.3001 the signed output entered 0.8 +/- 0.025 on tick 398. An output can be settled yet indistinguishable from another.
* **Separation** gives the first tick at which a pair of opposite pulses has an output gap at least as large as minimum_gap from then on. For +/-0.3001 the signed gap reached 1.2 on tick 374, before either reading settled. With the squared output it stayed zero. A null time includes a reason.

At fixed resolution, moving the pulse arbitrarily close to an unstable separator can postpone a decision beyond any finite deadline. Every finite composition is continuous. Exactly at 0.3 the mathematical state stays there, so nearby pulses initially remain close for any given finite number of ticks. They ultimately approach different resting places. Finite lists of starts do not establish a uniform decision time.

## What the counts mean

The [pass](distinctions.py) folds the pruned compiler schedule into a quiet map f(x) and a current readout r(x). It checks that a pulse from reset sets x directly. Constants and pulse samples are JSON integers or rational strings. All of [-1,1] is the allowed pulse domain. The starts list asks timing questions within that domain, independently of the count.

For a strictly increasing self-map on this interval, a state moves monotonically to the next fixed point in its direction of travel. It cannot jump over that point. The compiler solves f(x)-x = 0 and checks the direction on each side. Restoring states attract nearby states from both sides within the domain. This handles a slope of one, where the linear test alone is inconclusive. The identity map holds infinitely many exact values but restores none after a disturbance. Isolated unstable balances also do not count.

The distinguishable count is the largest subset of restoring states with pairwise disjoint closed output bands of the stated radius. Sort by reading and keep a reading whenever its band starts beyond the last kept band. This greedy interval selection works because all bands have equal width. The chosen subset need not be unique. At gain 1.01 the two destinations are +/-0.2. Radius 0.025 separates them, radius 0.25 does not. This says nothing about information in transients, adaptive actions, or which observations a creature wants.

## Timing without unrolling ticks

Reflect decreasing motion so the speed v(x) = f(x)-x is positive along the approach. The readout must be monotone on that path. Solve for the state at which it enters the requested band. Estimate elapsed ticks by integrating along the state axis to that boundary.

For one full step from a to a+v(a), let m and M bound the derivative of v over that step. At distance s into the step the speed lies between v(a)+ms and v(a)+Ms. Integrating their reciprocals shows that the integral of 1/v lies between 1/h(M) and 1/h(m), with h(d) = d/log(1+d) and h(0) = 1. Thus integrating h(m)/v gives at most one unit per step and h(M)/v gives at least one per complete step.

The implementation uses a fixed spatial grid clustered toward both ends. For each cell it brackets every step touching it using the sorted images of grid edges, then bounds speed and slope using polynomial derivatives. The lower integral includes a possible last partial step. The upper integral counts at least all preceding complete steps. Take the ceiling of the lower estimate and one more than the floor of the upper estimate. The grid evaluates the polynomial at many independent points. It does not feed any answer back as the next input. This can cost more than a short replay.

The polynomial analysis uses symbolic arithmetic. The time windows use floating point estimates with padding, not certified interval arithmetic. Near cancellation, extreme scales, or a gap touched only in the limit, use care. The scalar subset has one delayed register initially zero, one tick of delay, fixed scalar inputs besides the pulse, addition, multiplication, copies and negation. Intermediate polynomial degree is capped at 12 and the quiet derivative must be strictly positive throughout. Pair timing additionally requires odd feedback and a monotone absolute gap. Unsupported graphs, including coupled learned volumes and oscillating maps, are outside this first pass. Algebraic root isolation can also fail on unsupported expressions.

## Reproduction

    python -m volumes.freeze_distinctions new_forecast.json
    python -m volumes.check_distinctions new_measurements.json
    python -m unittest volumes.test_distinctions
    python -S -m unittest volumes.test_artifacts

The freezer reproduces the first [forecast](results/distinctions_forecast.json) from commit 3bc0dd9f. The [pair forecasts](results/distinctions_pairs.json) at fd3f8852 include their observer specs. The test suite regenerates them with Runner.step blocked. The checker reads the saved forecasts and executes the original unpruned schedules in float64 for 6000 ticks. [Measurements](results/distinctions_complete.json) and [prediction log](../log/2026-12-13/1118-predict-stable-distinctions-before-running-the.md) separate known examples from new timing checks.

Two research prompts informed this design. Cohen and Lengyel distinguish fixed-point existence from dynamical stability in a different class of [attractor networks](https://arxiv.org/abs/2507.10383). The lab's [chooser ring](../log/2026-12-13/0101-chooser-ring-settling-as-a-heat-question.md) showed growth before settling. Both motivated measuring the whole approach. Neither supplies the timing formula tested here.
