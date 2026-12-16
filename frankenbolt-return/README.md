# Does the old pressure still mean something?

[Prediction](../log/2026-12-16/1900-can-an-old-inspection-memory-return-after-a.md) · [Visits and probes](result/lives.json.gz) · [Choice audit](audit.json) · [History replay](history.json) · [Pool lead](../debt/pool/2026-12-16-an-old-pressure-context-restores-booth-choices.md)

**Exploratory lead.** One simulated learner recovered the first booth mapping under all five rules. A second did so under temporal modulation alone. The combined window tied the scrambled control on the strict test. Both successful seeds started with booth zero useful. Cross the mapping within each seed before attributing the difference to timing.

## Try seed 906

Run `python -B -m pandora.return_play --arm time --seed 906`. Each line starts from the same frozen end state. The three numbers set the multiplier of the original pressure, a second pressure input and the fraction of old memory contributions retained.

~~~text
.9 .004 1
-1 0 1
.9 .004 0
0 .06 1
~~~

Across 32 matched fluctuations, he bought only the original useful clue 25 times on the first line. With the recent pressure he selected only the opposite booth all 32 times. Removing the earlier writes left five correct old pairs. With unfamiliar pressure there were none. On the very first fluctuation the inspection requests for the two booths were +.005205 and −.005906 on the near return. After removing old writes they were −.001729 and −.002996. He skipped both. Their ordering survived. Here the old experience helped a choice cross threshold.

## How many actually switched?

Each row reuses the same four seeds. Each booth is tested separately from an identical state and noise. A strict pass requires buying only the old useful clue under a near return, buying only the other clue under recent pressure, and losing the old pair when the original memory contributions are removed. A successful history also showed the original choice on a majority of pre-swap probes. In this sample the first-fluctuation successes and histories passing a majority of the 32 strict tests coincide.

| Window | Successful histories | Strict pairs / 128 | Near return alone / 128 | Mean physical cost |
|---|---|---|---|---|
| Regulation only | 916 | 26 | 61 | .556587 |
| Spatial | 916 | 26 | 61 | .558673 |
| Temporal | 906, 916 | 45 | 86 | .554745 |
| Combined | 916 | 26 | 61 | .556331 |
| Scrambled relative phase | 916 | 26 | 61 | .556604 |

The 128 pairs are repeated probes on four histories. They do not give 128 independent learners. Seed 913 illustrates why switching matters. He could still pick the original useful booth but failed the recent mapping. Mean cost sums squared deficits after recovery over all training visits. It excludes the return probes. Temporal learning produced conflicting behaviour too. Seed 903 favoured the useless booth throughout the last block.

## What was supplied

[Pandora](../pandora/recurrence.py) reuses the validated Horizon board via Mendel, the [regulated inspection strip](../frankenbolt-regulation/README.md) and its four founders. After 96 dock lessons, five clones per founder make 288 visits. A clue costs .025 in each need. Two booths exchange reliability at visit 145, while a third always pays. At the same time a shared pressure of ±.06 reverses sign. Initial sign depends on the dominant need and initial useful booth on seed parity. The pressure is a designed contextual cue. It does not specify which booth pays. The existing sensory key binds it to touch and motor. No retrieval command or episode number enters the key.

The dock and two original glands still feel immediate consequences. Only inspection learning has a three-visit delay. The simulator queues bodily outcomes. The [live port](../volumes/recurrence.py) retains the chosen contact and prediction for three visits. This matching delay is supplied. No old outcome is shown again at return. The last three recent outcomes remain in transit. At the first would-be return, test a slightly weaker first pressure and .004 on the other pad, exact, recent and unfamiliar pressures. These are frozen inspection forks before feedback, not full return journeys.

All arms regulate transmission. The extra write multiplier is one plus .65 times the cosine of a phase difference. Spatial orders two and three give a difference of one turn around the volume. The temporal difference comes from two clocks affected by strain gain and forecast surprise. Combined uses the sum of those differences, scrambled adds an independent pseudorandom offset each visit. This implements the difference component directly. It does not simulate two independent mechanical wave media. The window affects writing only. The mean learning rates were .1507–.1526, without exact dose matching.

The original 144 writes finish arriving on visit 147. The evaluator takes a copy then and subtracts it after another 141 retention steps at .999 per write. This isolates the additive contribution to current memory. Later decisions, predictions and gain changes caused by earlier experience stay in place. The shadow has no behavioural vote during training. The mechanism demonstrates context-sensitive recall in an associative volume. It does not establish a need for interference, spontaneous timing or conscious recollection.

## Reproduce

~~~powershell
python -B -m pandora grow "Let's try it. Run the five configurations and see if Frankenbolt can rediscover the relevance of an old experience when similar circumstances recur." --body Frankenbolt --test recurrence --out return-fresh
python -B -m pandora verify frankenbolt-return/result
python -B frankenbolt-return/audit.py
python -B -m pandora.return_play --check
~~~

All 20 midpoint restarts including pending contacts and delayed outcomes matched. Full hive-disconnected replay and reconstruction of the inspection requests matched the archives.
