# Nine little predictions become one

**Exploratory lead.** [Original prediction](PREDICTION.md) · [Study](strip/request.json) · [Scores](scores.json) · [Traces](strip/traces.json.gz) · [Contact intervention](control.json)

## Move the boundary

From the project directory run `python -B -m pandora.grain_play`. Enter **9** for a straight strip. Press Enter until the nine dots have no bars between them. Each bar marks a pause to listen. Enter **3** to reverse the strip after step three. Press Enter to repeat. An x is a wrong step. Enter **9** to go straight again, or **q** to finish. You can move the reversal between any two steps. The live field keeps its experience.

## One run worth watching

Seed 903, side −1, charge dominant. Each number is the length of one prediction. The strip takes nine ticks whatever the brain predicts.

| Pass | Predictions | What happened |
|---|---|---|
| 1–2 | 1 + 1 + 1 + 1 + 1 + 1 + 1 + 1 + 1 | Sense, then confirm the local changes |
| 3 | 2 + 2 + 2 + 2 + 1 | Four pairs and a last step |
| 4–6 | 4 + 4 + 1 → 8 + 1 → 9 | Unequal forecasts joined too |
| 11 | 9 | Unannounced reversal after step three. Six wrong steps |
| 12–14 | 8 + 1 → 4 + 1 + 1 + 1 + 1 + 1 → 2 + 2 + 1 + 1 + 1 + 1 + 1 | Previous shorter predictions resurfaced |
| 18–22 | 3 + 6 | One listen at the start and one at the new boundary |
| 23–25 | 3 + 1 + 4 + 1 → 4 + 5 → 9 | Straight strip again |

On pass 11 the first forecast expected .315 relief of the dominant need. It worsened by .105 instead. The brain could not hear that mistake until the act ended.

## The price of listening

All 24 simulated courses ran for 30 passes. Lengths 7, 9 and 11 crossed with two needs, both physical polarities and two reversal locations. Noise seeds are shared across mirrors. Passes 1–10 were straight, 11–22 reversed the suffix and 23–30 were straight again. Each pass reset bodily needs, with no reset of the memory.

On pass 10, 21/24 had one whole-strip forecast. All 24 shortened their opening act after the first surprise. By pass 19 all 24 split exactly at the reversal and stayed there through pass 22. At the end 23/24 had a single act again. The longest strip sometimes left a separate final tick. All launches were counted. No forecast was truncated by the boundary.

| Policy | Wrong ticks | Listens including launch | Cost |
|---|---:|---:|---:|
| Listen every tick, also the joining cut | 119 | 6,480 | 1,739 |
| Fixed at four, best of 1–11 | 336 | 1,920 | 816 |
| Keep missed parents | 1,411 | 1,341 | 1,746.25 |
| Join and reopen | 264 | 1,922 | 744.5 |

The evaluator charged one wrong tick per error and a quarter per listen, as declared before running. The body received no such score. Free listening favors a single step. These comparisons concern one family of repeating strips and one weighting. Changing need mid-act, unfamiliar timing and transfer to new strips remain open.

## Was there a prediction inside the long act?

[Matched test](CONTROL.md) · [Code](control.py). On a straight nine, reversing the expected bodily change while holding timing, first motor and actual outcome fixed shortened the next prediction from nine to eight. Restoring it restored nine. A temporary .15 overload that disappeared before the endpoint left the next forecast at nine. Two different journeys can look identical to this port.

## What supplied the behavior?

[Pandora](../pandora/grain.py) preserves the acceptance and its antecedent, runs the strip, records requests and delivered directions, and grades separately. [Mendel](../mendel/oriented.py) validates the [existing recipe](strip/genome.json) and reproduces the [fine Horizon board](strip/board.json) exactly. The subtree uses main 50352ac6 plus the nine existing trial words and dock geometry from research/clown-foresight at 2e7db14a. The spring method was renamed to coexist with the portable runner's kernel identifier.

[Grain](../volumes/grain.py) projects the local polarity and bodily deficits onto the inherited 48 sites. Two coupled motor sheets compete at each listen. The simulator holds the sign of that request for the recalled interval. The strip advances at one tick per step. Direction changes the next bodily deficits, not travel speed. The motor circuit, hold, odometer, pairing conditions, activity threshold and error tolerance were supplied. No outside chooser picks a turn or a span in the live arm.

Each [oriented tissue](../volumes/oriented.py) associates local odometry and a motor copy with a relief vector on one face and duration plus contact strength on the other. The highest active contact is read directly. Two adjacent confirmed predictions with equal motor direction write the sum of their predicted changes and durations into a higher layer at the first contact. The children remain. A miss depresses the parent. Layer allocation and the joining rule are designed scaffolding. Forecasts, their duration and the resulting listening boundaries are learned. This demonstrates compression of same-direction runs in an isolated simulated port. It does not show invention of the merging law, multi-action plans, independent learning of steering or a physical T1 capability.

The 72 live and control trajectories reproduced the remainder of each life after a separate-process restart just before pass 13. The life processes monitored Python socket and process attempts and checked hive imports. No calls were recorded. [The independent audit](audit.py) checks delivery, actual relief, errors, clipping, and matched fixed-span controls.

~~~powershell
python -B -m pandora grow "Yes! Do it" --body Frankenbolt --test grain --out grain-fresh
python -B -m pandora verify frankenbolt-grain/strip
python -B frankenbolt-grain/audit.py
python -B frankenbolt-grain/control.py
~~~

[Verification pool lead](../debt/pool/2026-12-16-an-isolated-frankenbolt-port-can-join-learned.md). Next try a separate fast interruption signal during an otherwise accurate forecast. Keep the cancelling disturbance and check whether the signal catches it without breaking the undisturbed nine.
