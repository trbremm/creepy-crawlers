# A swimmer that learns to anticipate its next sensation

Owner goal, starting at 3171fa26

> Oh wow! Take a look at all relevant research and let's make him even smarter without coding any behavior directly

Prediction before testing. Use one operational meaning of smarter from T1_BODY. Can the free swimmer learn a forecast of the next joint angle that beats holding the last angle, across new sensory histories? I expect at least 20% lower pooled squared error after six seconds on the original swim and three new layouts. A stronger rival extrapolates the last change. Compare both on identical records, including unmodified founder records. Check if learned weights still help when frozen and if differences reach delivered commands. Test retention of locomotion, pulse and senses, save and resume, and record costs. No claim about learned goals, preference or feeding.

Lookup. L147 cautions against credit without sensing the cause. L70 calls for rival explanations for surprise. L231 separates matched replay from a moving body. The free swimmer's running expectations are the baseline. The older kraken hunt prescribes actions and cannot supply this goal. Keep the 3D colony growth, eight delayed lobes, Ink body and existing readouts. Reuse Aster chart's local forecast-error update idea, adapted to the local differences of a cell's sensory history and its homologues. The existing chart's T1 seam geometry cannot attach directly. Chorus arrival and Kraken recovery suggest preserving separate delays and testing for sensitivity to the right history. Spark II's trailing control and the time-split judge results motivate prediction before sample access and a separate frozen interval. Compare to the original before changing any default.

Before fresh tests. In all four swims the learner beat extrapolation on angles. Now challenge the interpretation that it just memorized a steady pulse. Predict beating hold during the first 20 updates of an unexpected load but a weaker improvement over linear extrapolation. Compare trained weights against a cold learner on the identical test sequence. Check a process boundary during the load.

## What grew and where

Pandora's free-kraken route retains the request verbatim and scopes it to this experimental question. It has no general language planner. Mendel validates a bounded extension to the seed 11 colony and develops the exact same 256 cells and delayed links. The new genome specifies three local delays, .08 learning rate and .25 expression. These are experimental settings, not selected on a score. Each receptor starts with five zero weights. At each tick the live tissue compares its previous forecast to its new sensation and adjusts them using normalized error times the stored inputs (energy floor .0001, weight limits +/-1.5). The inputs are three successive differences at the same receptor and the latest differences at the homologous sites in the adjacent lobes. This adds local plastic sensory connections. It leaves the original recurrent graph, sensory mapping, motor projections and body unchanged.

The next prediction is the current reading plus a learned change. One quarter of that predicted change is subtracted from the next existing curiosity error, preserving the slower running expectation. All receptors use the same law, including light, touch and effort. Only joint angles have been evaluated. There is no action label, reward, goal vector, pulse schedule or teacher. The result is a local sensory predictor within a live colony. It has no supplier for learning action value or noticing a missing skill.

Relevant controls from [Aster chart](../../volumes/aster_chart.mjs), [Chorus](https://github.com/trbremm/creepy-crawlers/commit/0cdb233a), [Spark II](https://github.com/trbremm/creepy-crawlers/commit/5330573f), [Kraken recovery](1140-kraken-recovery.md), [T1](../../pandora/T1_BODY.md) and [time split](../2026-12-16/2206-hive-3-0-menu-test-results-and-a-correction.md). L208 motivated cutting the path to delivered controls. No model or hive process participates. Tests deny fetch, web sockets and Node socket connections and count attempts. This is a runtime guard, not an operating system network sandbox.

## Replay

From the repository root with Node 22 and Python 3.13 run the following. Substitute the exact owner goal above for GOAL, as a single string argument. Use a fresh output directory to regrow. The committed receipt is independently replayable.

~~~sh
python -m pandora grow "GOAL" --body free-kraken --out spawn/local/forecast-fresh
python -m pandora verify kraken/results/forecast-v1
node kraken/forecast-challenge.mjs
node kraken/forecast-ports.mjs
node kraken/free-test.mjs
python kraken/check_free.py
~~~

Serve docs over HTTP and open /kraken/?brain=forecast. The original remains the default at /kraken/. Rebirth resets all practice. The browser's rolling one-second RMS in degrees differs from the study's pooled squared errors. Phone-width controls, freeze, disconnect, pull, switch and rebirth checked in Edge.

## Measurements

[Eight ten-second swims](../../kraken/results/forecast-v1/results.json). Give both bodies the same four initial food rotations (0, .117, -.331, .508 radians). Keep their subsequent feedback live. Score the last 200 ticks after 300 ticks of practice. Replay each record independently, with the same sequence of 64 angles for each comparator. Sum squared errors across joints, times and layouts before dividing. Holding repeats the last value. Linear extrapolation adds the last change. Frozen retains the learned coefficients but stops updating at six seconds.

| Recording | Online / hold | Online / linear | Frozen / hold | Frozen / linear |
|---|---:|---:|---:|---:|
| Original | .1284 | .4536 | .1805 | .6377 |
| Learning swimmer | .0856 | .5284 | .0877 | .5414 |

No writes from birth or muting the learned correction reproduced every original command on the original tapes. Muting at the six-second checkpoint changed requested torques on all four live starts (maximum absolute differences .000084 to .000298 per start), and delivered actuator controls changed as well. Restart from the same JSON state reproduced the next 20 ticks. The learning swimmer travelled 5.71 to 6.24 m versus 5.57 to 6.14 m displacement. Remaining energy .759 to .777 versus .759 to .788. Both ate zero. Seven grouped jet rises in each candidate's last four seconds. No evidence that extra travel was useful.

[Port checks](../../kraken/results/forecast-ports.json). Freeze the six-second weights on the candidate's tape. Sum squared errors in radians squared across all four records. Full .416, drop the two older changes but retain neighbours 1.160, remove neighbours but retain local history 3.246, use the opposite lobe's weights .476. The full forecast reproduced the independent frozen replay within 1e-10. These are cuts after learning, not retrained narrower models.

[Three new pulls](../../kraken/results/forecast-challenge.json). New food orientations, tip, direction and load specified in the script. After six seconds, hold a spring .65 m sideways for 20 ticks then release. Score forecasts stored before the next physical reading. During the pull the learner beat hold in all three but had 1.82 to 2.55 times the error of linear extrapolation. In the first 20 ticks after release it still lost to extrapolation. In the following 80 ticks it beat extrapolation but lost to a learner whose weights were cleared at the pull. Retaining past practice can hurt. All three loaded states restored in fresh processes and matched the uninterrupted SHA256 after eleven ticks.

One birth across several histories, no independent replication. This tests immediate anticipation and influence on movement. Next test whether the same experience can improve predictions of the consequences of different motor intents at matched state before claiming better choices.
