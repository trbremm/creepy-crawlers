# What would the next sensation be?

[Prediction](../log/2026-12-16/0000-extrapolator.md) · [Mendel recipe](genome.json) · [Runtime](../volumes/extrapolator.mjs) · [Evaluator](../pandora/extrapolator.mjs) · [Results](results.json)

    acceleration ──┬─→ integrated velocity ─→ left lobe ─┐
                   └──────────────────────→ right lobe ─┴─→ stem ─→ roll ─→ body
                                                             ↑        │
                                                    forecast │        │ motor copy
                                                  next tick  │        ↓
    acceleration + integrated velocity ─────────────────→ extrapolator
                                                         ↑
    next actual acceleration ──────────────────────── prediction error

The body closes the loop by supplying the next acceleration. No velocity sensor, location, wall flag, future outcome or target reaches the volume. This is an exploratory prototype on the previous simulated shoebox, with the hive disconnected throughout life. There is no physical route.

## Anatomy and timing

The [reader](../mendel/extrapolator.py) validates a child of the 256-piece recipe. The two 16-cloud lobes receive inferred velocity and acceleration respectively. Their mean proposal enters a new shared spring-cloud stem. The stem's second input receives the previous forecast divided by 0.45 m/s² with a fixed gain of 0.12. Its own output supplies the first and all subsequent motor requests. The command adapter limits speed and converts to polar form. A copy of the encoded command is committed to the predictor before physics advances. The twin confirms that the command actually entered its motor port. Achieved movement remains unknown until sensing.

A separate field with 48 sites and 107 bonds uses the same geometry. Three channels project acceleration, inferred velocity and the motor copy onto local planar axes. Neighbour exchange spreads the signed activations. Each site has three plastic contacts. Their contributions sum on the local axes to predict a two-component acceleration 20 ms ahead. Next tick, each site's projected prediction error updates its contacts using the previous activations and a normalized delta rule. Weights start at zero. The coupling, initial wiring and learning rule are designed. No physics coefficients were fitted into the predictor. These tests do not establish that spatial coupling is necessary.

## Three noisy lives and three matched feedback cuts

Each run starts at rest and lasts 30 seconds. During the final 20 seconds the volume continues learning. Each prediction is scored against the next noisy sample before training on that sample. The sensory-only control learns on exactly the same history with the motor channel blanked. A separate closed-loop cut zeros only the return into the stem. All three cuts leave tick 1 unchanged and first alter motor intent on tick 4. They change trajectories. No reward or task tests whether the changes help.

| Root mean square vector error in m/s² | Seed 11 | Seed 29 | Seed 47 | Pooled |
|---|---:|---:|---:|---:|
| Live forecast | .0222 | .0470 | .0485 | .0410 |
| No motor copy | .0281 | .0548 | .0507 | .0461 |
| Zero acceleration | .0359 | .0596 | .0529 | .0505 |
| Repeat current acceleration | .0650 | .0990 | .0846 | .0840 |

## Imagining a different action

Every tenth tick after the first ten seconds, the evaluator probes the same learned state with the planned command, zero command and reversed command. These queries neither move the ball nor write the learning trace. Only after all three predictions does the evaluator fork the exact body pose to measure each next acceleration without observation noise. The extra actions never enter the live body. The two unexecuted alternatives give 600 comparisons across the three intact lives. Pooled error was 0.0346 m/s² against 0.0853 when reusing the planned action prediction. Swapping the labels for forward and reverse raised the three-way error from 0.0308 to 0.0839.

At 20 s in [seed 11](11-live.json.gz), the forecast for the vertical component was +0.016 for the planned command and −0.041 for reversing. Isolated physical continuations gave +0.030 and −0.036 m/s². This tests immediate action-conditioned prediction. The probe supplies the alternatives. Generating possibilities, selecting one, estimating confidence and imagining multiple steps remain open.

## Replay

Run python -m pandora verify frankenbolt-extrapolator from the root with NumPy and Node 22. Each compressed file contains rows, branches and a midpoint brain checkpoint. The verifier reruns each closed loop, compares all recorded data, then starts another process from the saved checkpoint to replay the remaining 750 recorded inputs and check predictions and motor requests. The earlier pilot had a checkpoint aliasing error and is retained separately.
