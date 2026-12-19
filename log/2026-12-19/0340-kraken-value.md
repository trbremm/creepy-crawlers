# Which pressure openings earn their keep?

Before the replay. On c2ebe76e3, #832. L231 links the offset forks
and the round-one fixed control. Reuse the same three frozen pupils,
phase pairs, signals and rotated poses. Compare every subset of four
apertures of the same size within each trial, including the actual
choice. Average uniformly within trial before adding across trials.
Preserve zero voltage, all closed and all open cases, including ties.
I expect positive total gains on direction and complete holds at each
pose, with weaker gains on the positive phase shift. Check the original
80-tick score separately. Report pupil exceptions including 211.
This tests placement conditional on spend. It cannot show when to ask.
Never put the reference masks in the animal's policy.

Before scoring alternatives. The prior live masks contain 62 single
and 34 double openings per pose, no closures. Split these strata,
check how often the informative pressure band was included and how
often the return vanished. Seed 211 uses two openings throughout the
positive shift. Separate success at choosing the informative band
from preserving its sign. The hidden band enters the evaluator only
after the environment has supplied the physical pressure.

## Method

The previous [frozen controls](0311-kraken-join.md) allow listening
cost to drift per trial. Here each restored pupil chooses once from
the local waves. Keep that mask as the live arm and rerun every
other mask of equal size in a separate physical fork. MuJoCo starts
each fork from the same saved brain and pose. Pressure returns use
the same hidden sign and distractors. Mandated alternatives are
interventions only. The existing bilateral eye coupling and live
mantle still drive each reach. No hive, no new training or tuning.
Run offline from the project root using Node 22 and Python 3.

    foreach ($i in 0..2) { node kraken/k19_value.mjs kraken/results/moire-v1 $i kraken/results/k19 }
    python -B -S kraken/k19_value.py
    python -B -S -m unittest kraken.k19_score_test kraken.k19_value_test

The report lists observed, uniform expectation and paired difference.
Each encounter has weight one. Its four or six alternatives including
the learned choice divide that weight equally. Counts by pair combine
the two target signs before classifying a win, tie or loss. Phases
are in negative then positive order within seeds 101, 211 and 307.
An unchanged choice must reproduce the archived row exactly. A
missing or duplicate mask invalidates a trial. The trial count is
96 per pose, not the number of forks. The poses reuse the signals.

## Outcomes

1,356 physical forks, 452 per pose. All 288 original live rows
reproduced exactly. Six tests passed, including mask duplication,
sign reconstruction, silent contact and equal weighting. Within a
pupil and pose, identical summed pressure always gave identical
first contact, tick and hold duration. These repeated responses
share starting states and are not independent replications.

At 130 openings per pose, cost 9.75 in training units for either
placement policy, direction scored 80/96 versus an expected 60.25.
The net scores are 70.25 and 50.50. Across 48 sign pairs the learned
placement won 32, tied 3 and lost 13. Negative phase shift gave 45
versus 30.33 of 48, positive 35 versus 29.92. All six pupil by shift
contrasts were positive. The weakest, 211 at +0.4, reached 11/16
versus 10.17. Its earlier loss to the cheaper fixed mask still stands.

|Pose|Full live|Full uniform|On time live|On time uniform|
|---|---:|---:|---:|---:|
|-0.08|81|60.42|81|60.42|
|0|81|60.42|33|26.50|
|+0.08|83|59.75|29|22.50|

Every correct first contact completed 25 ticks. Both rotations retain
a full advantage. The original silent cut still beats live at tick 80
in the centered and positive poses. It spends nothing. Equal-cost
placement alone cannot settle when paying is worthwhile.

### A correct channel can disappear

Of 62 single openings, 50 included the informative band. Direction
scored 56 versus 38.75. Every one of the 34 double openings included
the informative band, yet 17 sums were zero. The minus fallback got
only seven of those 17 right. Double openings scored 24 versus 21.5,
with seven winning pairs, three ties and seven losses. The comparison
cannot identify the causal benefit of adding a second aperture because
the pupil chose its count on different signals. The moire fringe
received a single sum by construction. Timing, location and sign can
be lost there even when the right evidence was purchased.

## Overnight handoff

For #834 consider the first irreversible loss at summation. A next
control can replace the other aperture with silence or preserve the
two returns separately at equal cost. Do not feed the informative
index into the animal. Leave selection of the reserved #835 challenge
until after motion. #833 is next. Keep #846 behind the challenge and
keep the #829 receiver failure as a separate block on growth.

Five of nine scheduled checks complete on local runtimes, four pending.
Codex assisted all nine, including coordination. Zero GPT-free passes.
Other help and turns unknown. Growth check passed 43 tests. Independent
verification remains open. No new learning claim.
