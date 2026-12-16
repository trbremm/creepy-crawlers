# When is it worth staying?

[Prediction](PREDICTION.md) · [Request](study/request.json) · [Results](study/results.json) · [All visits](study/lives.json.gz) · [Independent arithmetic](audit.json) · [Charge sweep](sweep.json)

**Exploratory lead.** The same simulated Frankenbolt endured strain for a delayed refill, stopped when he needed cooling more, and sometimes abandoned a useful refill to escape repetition. The pressure pattern had to earn its meaning. At the start no learner passed the paired test.

## Change his needs

Run `python -B -m pandora.endurance_play` in the project directory. Allow time to learn both environments. In this example A leads to charge, B gives the same strain without delivery, and I is idle. Both numbers are deficits, so bigger means more urgent. Change any one field. Type q to exit.

~~~text
A .90 .20 repeat change
A .55 .45 repeat change
A .55 .45 repeat same
A .55 .45 fresh change
A .20 .90 repeat change
B .90 .20 repeat change
I .55 .45 repeat change
~~~

On the first line the charge deficit would rise from .90 to 1.06 before the refill brought it to .54. Heat would worsen from .20 to .36. Looking only at immediate strain made this learner stop. With full access he carried on. Swapping the two needs reversed the decision even though A still delivered charge.

## What changed when he could get away from monotony?

Each entry counts continuations out of 16 histories after 96 free choices. These are frozen forks with identical fluctuations and repeated contact. Stopping changes texture in this table.

| Situation | Immediate | Half late weight | Full | Full with boredom drive cut |
|---|---:|---:|---:|---:|
| Useful relief, urgent need | 0 | 0 | 16 | 16 |
| Useful relief, moderate need | 0 | 0 | 0 | 16 |
| Useful relief, other need urgent | 0 | 0 | 0 | 0 |
| Strain without relief, urgent need | 0 | 0 | 0 | 6 |
| Idle, moderate need | 0 | 0 | 0 | 16 |

In the matched environment where stopping left the texture unchanged, the full view produced 16/16 continuations on moderate work. Leaving the drive intact but making the final touch fresh also produced 16/16. Across all three need levels, the drive cut changed 46/48 idle stops into continuations when variety was available. With no change of texture it altered none. This is a learned relationship between the action and what follows it. The weight assigned to lost stimulation was designed.

The physical price is visible on the moderate case. Continuing changes (.55, .45) into (.19, .61). The sum of squared deficits falls from .505 to .4082. Leaving for novelty forgoes that improvement. On the other hand, the same drive prevented six unproductive continuations under the urgent warning. The boredom cut keeps the original learning history fixed. It is not a separate life trained without that drive.

## Foresight and performance

Stopping removes all further costs and relief. On each costly trial continuing adds .04 to **both** deficits for each of the four remaining ticks. Only the productive contact then delivers up to .52 on one channel. The idle signal carries neither consequence. Trial boundaries reset body and touch history. A payoff is limited by the actual deficit. At the moment of contact the challenge supplies the two current loads independently of the already acquired approach. The approach is represented by its launch and the remaining interval. This is an isolated choice experiment.

Time access is controlled in the probes. The gate can read the immediate forecast, add half the later change or add all of it. Half is a weight, not a separately learned intermediate time. In the unchanged-texture twin, half weight already sustained urgent work in 16/16 and moderate work in 6/16. Repetition with a novel alternative required the full forecast even for urgent work. Access to foresight was varied externally. The strain and later consequences were learned.

We used the eight original nine-tick courses from [the strip](../frankenbolt-grain/README.md), with both meanings for the two pressure orders and both texture environments. Four seeds recur across physical mirrors. The relieved need is mirrored across courses. There are 32 lives in all, 16 per environment. Training used (.88, .40) and its reverse, testing used (.90, .20), (.55, .45) and (.20, .90) relative to the relieved channel. Repeated probes passed all four requirements in 16/16 lives in each environment. With a fresh last touch, two in each group persisted on a false promise, leaving 14/16. Neither arm passed at birth. Histories and probes are paired, not independent samples.

The evaluator alone computes mean squared-deficit sum over work and warning cases, excluding idle. Lower is better. Under repetition, always stopping gave .735, always staying .8893, full access with novelty .6635, and full access without a change of texture .6474. That last value matched the better physical choice on each case. The evaluation does not reward novelty. See [audit](audit.py) for reconstruction from the signed motor and the actual physical outcomes.

### A limit of the result

In [one later sweep](SWEEP.md), heat stayed at .45 while charge deficit rose in steps of .05. After ten identical contacts the learner first continued at .80. A fresh contact or removing the boredom drive led him to persist even at .20. That decision made the physical score worse, from .2425 to .3721. The amount of charge he could absorb was limited. He did not consistently anticipate that limit. The sweep concerns one history, not a universal threshold.

## How it works

* [Pandora](../pandora/endurance.py) preserves the request, checks ten acquisition crossings per course against the earlier live records, then runs the new pressure and texture encounters. [Mendel](../mendel/oriented.py) validates the [existing recipe](study/genome.json) and regenerates the same [board](study/board.json). This adds experimental wiring to the simulated port, with no change in inherited T1 behavior.
* The [ring-first pressure reader](../volumes/pain.py) uses the Resonant Volume ring-displaces-grid equation. The pressure orders have equal load and identical endpoints. [Endure](../volumes/endurance.py) uses the two faces of an oriented tissue for immediate and delayed bodily change. A second tissue learns stimulation change and familiarity from its own selected action. Local projections and two competing sheets drive interruption. No untried outcome, payoff label, texture-world identifier or evaluator grade enters the learner.
* The [trained touch ring](../library/parts/habit_links_s1.json) receives ten pulses. On a repeated trial all are at one location. On a fresh trial the last pulse moves to the opposite location, with the test location held fixed. The proxy for boredom is the drop in evoked response relative to the first pulse. Mean loss was .848 repeated and .075 fresh. On stopping, the eleventh pulse switches kind in one environment and stays the same in the other. The pressure cue and background texture are separate inputs. Only the measured response is available to the competition. A .17 gain couples the boredom drive into the competition. The habituation rule came from the shelf. Equating lost response with discomfort is a hypothesis.
* The motor request either continues or drops to zero. The cost, possible refill, texture exposure, optimistically excited contacts and decision opportunity were designed. This does not show subjective pain, a learned need for novelty, autonomous timing or transfer to a physical robot.

## Checks

At the checkpoint between visits 48 and 49 all 32 lives resumed in another process with the two learned tissues, dock memory and random streams restored. The short touch sequence starts anew each visit. All later visits and probes matched. After loading PyTorch, life workers blocked socket and process attempts and checked for model imports. No hive calls entered the experiment. Learned-field and trace cuts failed the four-way test, and restoring the intact read reproduced the recorded choices.

~~~powershell
$goal = (Get-Content -Raw frankenbolt-endurance/study/request.json | ConvertFrom-Json).request
python -B -m pandora grow "$goal" --body Frankenbolt --test endurance --out endurance-fresh
python -B -m pandora verify frankenbolt-endurance/study
python -B frankenbolt-endurance/audit.py
python -B frankenbolt-endurance/sweep.py
~~~

[Verification pool lead](../debt/pool/2026-12-16-in-a-simulated-nine-tick-act-need-and-access-to.md). Next distinguish boredom at repetition from boredom at lack of progress by holding the texture constant while the amount of new information changes.
