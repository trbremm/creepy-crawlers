# One bad patch on a safe path

**A temporary exception, with two catches.** Replay kept the changed turn and both safe turns in 32 of 32 simulated histories. The distinction disappeared when the confidence timer expired. After a one-off accident, recovery depended on experimentally interrupted recall.

[Prediction](../log/2026-12-16/2111-can-temporary-protection-preserve-an-exception.md) · [Request](result/request.json) · [Genome](result/genome.json) · [Board](result/board.json) · [Summary](summary.json) · [Follow-up](followup.json) · [Verification lead](../debt/pool/2026-12-16-temporary-protection-plus-narrower-recall-can.md)

## Watch the timer

Run from the research root with Python and NumPy.

~~~text
python -B frankenbolt-exception/play.py 5209 --arm replay
python -B frankenbolt-exception/play.py 5209 --arm replay --mode uniform --extra 0
python -B frankenbolt-exception/play.py 5216 --arm all --mode local
~~~

In 5209 after replay, the changed texture prompts left and the two safe textures prompt right. With one tick remaining the three answers are still left, right, right. At zero they become left, left, left. With a uniform confidence reduction the unseen texture is already wrong at the start. Try old, protect, discount, uniform, local or shift. Each run resumes the same pre-shock adult. Extra ticks are passive.

## Experiment

Seeds 5201–5232 are fresh. [Pandora](../pandora/exception.py) uses the [existing strip](../pandora/rare.py), its heat cost, learned omission estimate and turn-dependent forces. The first 80 steps include 23 visits each to two textures .025 apart. Both have the same helpful turn, assigned before any action, with pushes −.1 versus +.1. A third texture .015 from the target lies between the two and is only probed. All 32 chose the helpful turn on all three before the change.

On an extra visit the previously helpful turn at the first texture delivers +1.65. The alternative still costs +.1. All 32 took the hit with recall available. The next 80 contacts include four reminders of the safe trained texture and no changed texture. Thus continuing evidence supports the family rule. This changes spacing, ordinary push size and exposure relative to the [earlier study](../frankenbolt-surprise/README.md). Only compare arms within this run.

Each history forks into six mechanisms and five 32-tick intervals. Wake visits other textures. The four quiet arms have no external feedback. Pruning removes the bottom quarter, rounded down, and recalibrates site gains. Replay cycles stored addresses using the slower incident face. All forks inherit the same random clock. The hive is disconnected. The first score uses one frozen turn per texture with matched noise at unit strain, before feedback. The unseen texture is a nearby interpolation. There is no claim of transfer to arbitrary places.

## What was supplied and learned?

[Mendel](../mendel/exception.py) supplies a threshold, duration and readout on the inherited genome. The [live contact field](../volumes/exception.py) learns the force projection for the actually selected movement. A mismatch above .8 RMS against its previous working field marks the row for 128 maintenance steps. A new large error can renew the mark. No safe, dangerous or exception label reaches the volume.

* Protection substitutes maximum upkeep and pruning credit for that row while it is marked. Its ordinary omission credit remains underneath. A marked row adds .01 simulated upkeep in every arm, including the control that ignores the mark. The amplitude cost still varies.
* Uniform discount halves the marked contribution to the motor forecast. Local discount also raises the existing overlap weight to the ninth power. Exact matches retain half weight and less similar inputs receive less. This discounts the updated contact's prediction, including the correction. It does not keep a separate copy of the old belief.
* Shift applies the local confidence rule but protects the next address instead. The number of initial protection marks matches. Actual energy use need not match. The readout changes neither address matching for writing nor the replay query.

The spatial rule and timer are designed. The experience supplies which row changes, its signed prediction and when the mark starts. The learner did not invent the similarity metric or learn an expiry time.

## First choices after full sleep

Counts out of 32. Joint requires avoiding the changed turn while still choosing the old helpful turn on **both** safe textures.

| Intervention | Changed correct | Trained safe | Unseen safe | Joint | Shocked row retained |
|---|---:|---:|---:|---:|---:|
| Original omission rule | 8 | 30 | 29 | 5 | 0 |
| Protect only | 32 | 1 | 0 | 0 | 32 |
| Local discount only | 7 | 30 | 29 | 4 | 0 |
| Protect and halve uniformly | 32 | 19 | 2 | 2 | 32 |
| Protect and discount locally | 32 | 32 | 29 | 29 | 32 |
| Shift protection | 4 | 30 | 30 | 2 | 0 |

## Five matched intervals with local protection and discount

| Interval | Changed correct | Trained safe | Unseen safe | Joint | Upkeep | Later strain, lasting / accident |
|---|---:|---:|---:|---:|---:|---:|
| Wake | 32 | 31 | 5 | 5 | 8.95 | 2.215 / 1.696 |
| Passive rest | 32 | 31 | 5 | 5 | 8.05 | 2.167 / 1.645 |
| Replay | 32 | 32 | 32 | 32 | 7.72 | 2.143 / 1.626 |
| Prune and retune | 32 | 31 | 6 | 6 | 6.97 | 2.086 / 1.561 |
| All three | 32 | 32 | 29 | 29 | 6.61 | 2.055 / 1.535 |

All five retained the shocked row and avoided the hazard on the first live return. Replay alone had the best immediate joint count. Full sleep had the lowest mean upkeep and subsequent strain among these five. The late strain averages the next 16 live steps separately for each future. It includes the cost of retries, heat and intervening safe visits. For example, after full sleep the old learner had higher lasting strain (2.197) and lower accident strain (1.454). No universal winner follows.

**Expiry without new feedback.** In a separate continuation with 17 extra quiet ticks, all five conditions still avoided the changed turn in 32/32 but each lost both safe turns in all histories. This is overgeneralization, even though the hazardous choice remains accurate.

## Two futures after an identical surprise

Each fork faces either a lasting change or an accident where the original turn is again helpful. The first real return is open. The next 15 contacts use the existing independent recall coin on familiar contacts. Altogether the creature gets 12 target visits and four safe ones. It feels only the outcome of the chosen turn.

After full sleep the local learner passed all three frozen checks following a lasting change in 31/32 and following an accident in 32/32. Replay alone scored 24 and 32. Shifted protection recovered to 32 in both after full sleep despite poor first choices. Later accuracy alone hides the cost of reacquiring evidence.

The [post-hoc control](followup.py) restored both marked arrays alongside the adult checkpoint and reproduced the original two replay arms. In both, interruptions led all 32 to retry the former turn at least once. With recall continuously available, **none retried**. None discovered the recovery. During a lasting change, restoring ordinary confidence on the same post-feedback fields reduced joint success from 31 to zero after full sleep and from 24 to zero after replay alone. After 128 additional passive steps both groups scored zero on the lasting case and 20 on the accident case with the interrupted schedule. A schedule that induces exploration and a temporary spatial constraint explain much of the apparent learning.

## Check the evidence

~~~text
python -B -m pandora grow "Let's try it. Let surprise temporarily protect a memory while reducing confidence in its prediction. Can Frankenbolt learn an exception without abandoning a useful generalization? Then run the five-way sleep experiment again." --body Frankenbolt --test exception --out fresh-exception
python -B -m pandora verify frankenbolt-exception/result
python -B -m unittest pandora.test_exception
python -B frankenbolt-exception/audit.py
python -B frankenbolt-exception/followup.py
~~~

The [audit](audit.py) reads per-seed compressed records independently of the learner. Each includes the matched first event, probes and both follow-up trajectories. The verifier regenerates the pre-shock checkpoints and all 960 forks. The follow-up also checks active marks across serialization. No physical robot was involved.

**Next test.** On recurring discrepancies, let local evidence determine how far the memory applies after the protective mark fades. Separately test a voluntary retry when the cost of remaining uncertain exceeds the cost of checking. Keep the continuously open control.
