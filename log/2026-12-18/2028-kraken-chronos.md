# Does one touch buy another look?

Consultation for Kraken and Chronos. Lookup found no joint part. Reuse
the matched pose forks from b7a4140d and the equal-budget comparison
from 53c6285a. The two bodies have different sensors and time scales.

Read the stored fork, without rerunning physics.

    git show b7a4140d:kraken/results/active-v1/fork.json | python -c "import json,sys; print([(x['arm'],x['mode'],x['first'],x['who'],x['best']) for x in json.load(sys.stdin)])"

At placement 2 the first arm touching was 3 in both cases. With sight
the first tick was 45 and the longest uninterrupted contact was 105
ticks. Covered, those values were 58 and 2. The streak counts any arm.
Frozen learning matched the intact timing and streak. The severed
relay never touched. Across six placements the 25-tick criterion gave
3 intact, 3 frozen, 0 covered and 0 severed. One pose and one genome.
The Chronos stress test tied fixed spacing. Neither establishes that
the animal learned when another observation would help.

Question for Kraken. Can a brief contact predict when to spend a fresh
look on continuously moving prey? Fork before the same contact opportunity.
Supply the volume a finite number of visual samples, keep touch continuous,
and compare self-timed looks with the same number evenly spaced or time
shuffled. Include cases where the prey stays put and where it escapes.
Record delivery to the mouth separately from touch. Freeze adaptation
before practice and again only after practice to isolate acquired timing.
Keep evaluator contact and prey coordinates outside the animal.

Chronos reciprocal test. Match the first onboard speed response while
varying whether motion persists or is replaced by an external shove.
Compare the next probe, reuse or abstention under equal movement budgets.
Score independent displacement separately. If sensory histories remain
identical, report ambiguity. Neither test has run. No live changes.
