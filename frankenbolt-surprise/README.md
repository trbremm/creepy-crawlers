# When a familiar turn suddenly hurts

Can a single surprise overturn a lifetime of learned insignificance?

**Sometimes.** One unexpected push changed the immediate turn in both conditions.
When recall was blocked on that encounter, every shocked motor trace survived
full sleep. When recall was available, every one was pruned. The earlier
[omission learner](../frankenbolt-rare/README.md) was unchanged.

## Try it

From the repository root, vary the force on one familiar turn.

```
python -B frankenbolt-surprise/try.py 4101 1.65
python -B frankenbolt-surprise/try.py 4101 0.025
python -B -m pandora verify frankenbolt-surprise/result
python -B frankenbolt-surprise/audit.py
python -B -m pandora grow "Do it" --body Frankenbolt --test surprise --out fresh-surprise
```

At 1.65 in history 4101, the blocked learner turned away on 32/32 probes
after full sleep. Restoring ordinary protection alone brought that to 14/32,
the same as an ordinary encounter. The audit prints avoidance, surviving rows,
histories with more and fewer avoidances than ordinary, and individual changes
at the other familiar texture, in that order.

## What we supplied

Pandora loads the prior genome through Mendel. The same live volume turns,
feels the selected push and updates its field with the hive disconnected.
The experiment saves 32 histories after 80 ticks (4101–4132), including
23 encounters with texture 0 in zone 0. Ordinary pushes were ±0.025.
We repeat that texture once, forcing the existing random recall gate open
or closed just for this visit. A matched ordinary fork tells us which side
will be taken. We put +1.65 on that side, 66 times the ordinary magnitude.
Only the realized push enters learning. An initial run set both potential
pushes high. The replay sets only the chosen side high and checks identical
observations. The design guarantees exposure and cannot test advance detection.

For each gate setting we run ordinary, shocked and shocked with the ordinary
post-contact protection restored. The last keeps the new force memory and
learned exposure estimates. The strip continues for 80 unrelated contacts
in zone 1, then forks five ways for 32 ticks. Wake stays in zone 1.
There is no second encounter with the target. Timing and the pruning fraction
are supplied. The shocks are simulated strain, with no injury model.

## Turns away from the experienced side

Each cell pools 32 matched fluctuations per history (1,024 tests, 32 histories).
These are frozen probes at unit strain, before feedback. For the ordinary
controls the same direction is scored for comparison. Avoidance helps only
if the hazard recurs on that side.

| Probe | Open ordinary | Open shock | Open reset | Blocked ordinary | Blocked shock | Blocked reset |
|---|---:|---:|---:|---:|---:|---:|
| Immediate |55|1024|1024|565|1024|1024|
| 80 contacts later |469|736|963|501|1024|963|
| Continued wake |519|556|724|525|1024|720|
| Passive rest |519|556|728|525|1024|722|
| Replay |523|544|661|525|1024|642|
| Prune and recalibrate |520|525|720|524|1024|702|
| Full sleep |523|525|647|524|1024|631|

The gate can change the initial turn. In the 15 histories with identical
initial turns, full sleep gave 480/480 avoidances with blocked recall and
252/480 with open recall. Both ordinary controls gave 251/480.
The blocked shock changed 334/1,024 individual turns at the nearby ordinary
texture after full sleep compared with its control. This spillover limits
how specifically we can say he learned the danger.

## Why the split?

The [learner](../volumes/rare.py) estimates effort without recall minus
effort with recall across overlapping sensory sites. The same push thus
increases or decreases the estimated value of remembering depending on
access. Mean protection credit went from about +0.024 to +0.090 blocked
or −0.088 open. Negative credit receives no protection and ranks low
during pruning. Restoring ordinary credit kept 27 blocked and 28 open rows
through full sleep. It reduced avoidance in all 32 blocked histories and
increased it in 26 open histories, with six ties.

The supplied rule can confuse an obsolete prediction with evidence against
remembering the correction. The split was visible before sleep. No sleep
advantage, autonomous sleep or general one-shot competence follows.
Try a hazard assigned independently of the turn and test whether a local
prediction error can protect the correction without spreading fear.

[Experiment](../pandora/surprise.py) · [Request](result/request.json) ·
[Genome](result/genome.json) · [Events and paired choices](result/results.json.gz)
· [Prediction](../log/2026-12-16/2040-can-one-costly-surprise-override-familiar.md)
