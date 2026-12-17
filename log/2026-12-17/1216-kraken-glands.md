# Can the swimmer regulate his own learning?

> He might need some glands to regulate himself

Starting at c20be8aa. Interpret this as an experiment in self-regulation of learning after the forecast failed on unexpected loads. No action rules. Prediction before testing. A fast and a slow field tracking local surprise should let an unfamiliar disturbance temporarily raise plasticity. I expect lower summed joint-angle prediction error over 20 ticks of pulling than the earlier fixed learner. A matching constant rate, a shifted signal and a spatial average could explain the effect. Compare these on the very same sensory samples. Record post-release costs separately.

Lookup on aster glands returned L214 (compare the mean) and L232 (beware supplied oscillations). Adapt prior-fluid gain and spatial diffusion from volumes/aster_glands.mjs to eight arm lobes. No imposed beat. The original two-pole mesh has different geometry. Reuse Kraken forecast-v1 and its three spring challenges. Keep the weaker linear comparison result from the prior work visible. Use separate new placements and timings to check transfer.


Follow-up prediction. After seeing the spatial mean lose but the matched constant tie or win, isolate the 20-tick pull from the rest of the history on parent recordings. I expect rates applied to their original lobe to beat an opposite-lobe swap. Compare also to a constant per lobe over just the pull and to reversing those 20 samples. The latter two have access to the future, so they are offline controls only.

## Reproduce

From the repository root with Python 3.13 and Node 22 run

~~~sh
python -m pandora grow "He might need some glands to regulate himself" --body kraken-glands --out spawn/local/glands-fresh
python -m pandora verify kraken/results/glands-v1
python -m pandora verify kraken/results/forecast-v1
node kraken/gland-swap.mjs
~~~

Serve docs over HTTP. Open /kraken/?brain=glands. Compare holding learning speed steady, releasing the clamp and changing the brain at rebirth. The numbers are multipliers on .08. The display caps bar height at 3x while printing the actual multiplier. Tested in Edge at 390 px, including a pull, clamp, switch and rebirth. Original remains the default.

## Mechanism

Pandora retains the request. Mendel validates a bounded extension to the same seed 11 forecast genome. Each of eight lobes has two simulated concentrations. Mean absolute prediction miss across its 32 receptors, with each miss m scaled to m/(.01+m), supplies release. The common .01 scale is a design choice and different sensory units may contribute unequally. At each step mix 12% of the adjacent mean into each field. Move the result toward release by .5 for fast and .035 for slow. The next update uses .08 times exp(2 times (fast minus slow)/(.02 plus fast plus slow)). This law and its constants were supplied. The fluids affect learning weights only, with no arm index, pull cue, action, desired direction or score. They do not model a specific biological hormone. The earlier learner and original swimmer remain available.

## [Six paired swims](../../kraken/results/glands-v1/results.json)

Each swimmer gets a spring on one tip for 20 ticks, then 100 ticks of recovery. The first three challenges reproduce the previous setup. The other three vary layout, side, arm and onset together. Each result array spans early practice, 80 ticks before the pull, the pull, 20 ticks after release and 80 later ticks. Measure the sum of squared prediction errors for all 64 next joint angles. Evaluate all learning variants on each body's own fixed recording. No test score enters its motion. The pulled lobe's rate on gland swims averaged .08046 before, .10277 during, .08328 immediately after and .08112 later. It rose in all six. This compares different windows of a live trajectory, not a paired no-load trial.

At four updates into a pull restore the whole body including the gland state. The next twelve steps reproduce the saved endpoint. Clamp only rates to .08 on the second copy. No immediate control difference. One step later all six have changed delivered controls (max component differences .000033 to .002824). This delay fits the path from weight to forecast to motor. No socket, fetch or WebSocket attempts in the guarded tests. No meals in either arm. The regulated swimmer displaced slightly less in all six. No evidence of improved foraging or survival.

Pooled pull error ratios, regulated divided by comparator, lower favours regulated. Constant uses each lobe's mean rate over the whole tape. Shift moves its schedule 50 ticks later with wraparound. Shared gives all lobes the instantaneous mean. Those are measurement controls only. Clamping from birth replicated the previous learner exactly.

| Recording | Previous learner | Constant | Shift | Shared | Linear extrapolation |
|---|---:|---:|---:|---:|---:|
| Previous learner | .9803 | 1.0187 | .8802 | .8827 | 2.1865 |
| Regulated | .9609 | 1.0007 | .8428 | .8780 | 2.1358 |

The modest pooled improvement over the previous learner hides losses in two of six parent recordings. Immediately after release and later, ratios against the previous learner were .9393 and .9867 on parent recordings. Linear extrapolation still wins under load.

## [Isolate the pull](../../kraken/results/gland-swap.json)

Keep the same regulated history on the previous learner's sensory tape until pull onset. Replay only the 20-tick window changing rate delivery. The unaltered branch exactly matches the first experiment. Own rates beat the opposite-lobe swap 6/6 (pooled ratio .8175) and the original .08 rate 6/6 (.9215). They beat each lobe's own pull mean only 1/6 (1.0102) and reversed order only 1/6 (1.0440). The latter two comparisons need future evidence. The spatial result does not establish optimal timing or the need for diffusion. Next separate spread from purely local sensing, with unpredictable onset. All trials share one simulated birth.
