# Why the designers find but don't choose

[Predictions](../log/2026-12-16/2119-choosing-under-a-noisy-judge-predictions.md) · [Results](../log/2026-12-16/2122-choosing-under-a-noisy-judge-results.md) · [Law](law.py) · [Test](test.py) · [Numbers](results.json)

The [recursive search](../frankenbolt-horizon/RECURSION.md) offered a memory candidate worth 19.263 mm/s² in hindsight and chose one worth 20.333. The [designers](../frankenbolt-horizon/DESIGNERS.md) showed the same gap. This folder explains the gap with one law, tests the fix the law predicts, and finds where the law does not apply.

## The law

A judge sees d = t + σz: the exam score t plus noise of size σ. Two consequences follow.

- **Two candidates.** The judge picks the worse one with probability Φ(−Δ / σ√2), where Δ is their exam gap. Near-ties are coin flips.
- **A set of candidates** (the breeder's equation R = h²S). Suppose the set's exam scores spread by τ. The judge keeps a fraction ρ = τ / √(τ² + σ²) of what the set offers. The rest, (1 − ρ) of it, is the gap between what was found and what was chosen.

That gap opens exactly when search succeeds. A good explorer fills its set with contenders within about σ of each other. τ shrinks, ρ falls toward zero, and the judge becomes a coin among them. Finding is scored with the exam, which is hindsight. Choosing gets only the design world.

## What the tests found

Motion and memory fail for different reasons.

**Motion: the judge is noisy, and the predicted fix works.** σ = 1.87 mm/s² with one design world. Fitted on the 32 training worlds, it fell as 1/√k with k averaged worlds (1.25, 0.77, 0.57 at 2, 4, 8). The fix the law predicts: once the contenders are within σ of each other, spend evaluations re-judging the finalists, not proposing more. The test kept the 1,536 recursive proposal sets frozen and changed only the judge. Exams used 8 fresh worlds that no judge saw.

| Judge | Regret (mm/s²) | Ratio | Law's ratio | Lines better (of 8) |
|---|---:|---:|---:|---:|
| Design world only | 0.416 | 1 | 1 | – |
| Top 3 re-judged on 1 more world | 0.367 | 0.88 | 0.78 | 5 |
| Top 3 re-judged on 3 more worlds | 0.324 | 0.78 | 0.60 | 7 |
| All 13 on 1 more world | 0.333 | 0.80 | 0.74 | 8 |

The direction held everywhere. The law over-predicts the regret (0.64 against 0.42) and the size of the fix, so its σ is somewhat pessimistic for the fresh worlds.

**When proposing beats re-judging.** For uniform search, each decision got 12 world evaluations (2,000 random sets per policy on fresh worlds). The law predicted the order of the six policies from training worlds alone, and the fresh worlds kept it:

| Policy | Chosen (fresh) | Law (training menu) |
|---|---:|---:|
| 12 candidates × 1 world | 9.98 | 10.41 |
| 10 × 1, top 2 re-judged | 10.18 | 10.44 |
| 8 × 1, top 4 re-judged | 10.44 | 10.71 |
| 6 × 2 | 11.29 | 11.34 |
| 4 × 3 | 12.42 | 12.44 |
| 3 × 4 | 13.66 | 13.54 |

A wide menu (τ ≫ σ) rewards more proposals. Re-judging pays only once the set has concentrated, as the recursive sets had. One rule covers both: **propose while the contenders spread more than σ; judge harder once they don't.**

**Memory: I first read this as individuality, and that was wrong.** A second life made the choice worse (ratio 1.27 to 1.34). The judge's own life looked nearly perfect (gap 0.001 to 0.010 mm/s²). But that judge and its exam used the *same samples*, only with different cues. In the [Hive 3.0 test](../log/2026-12-16/2206-hive-3-0-menu-test-results-and-a-correction.md) I split each life in time. A judge built from the first half of a life picked worse than another life's whole-life judge (regret 1.91 against 1.01). The two halves of the same life prefer different recipes in 3 of 3 lives. On recall with one position missing, lives agree on their top recipes (top-8 correlation 0.83 to 0.91). They disagree on full-context recall, which the published exam averages in. So memory is mostly the same story as motion: the top recipes sit closer together than sample-to-sample noise, and the judge with more evidence wins.

## The same law, applied to breeding the designers

[Predictions](../log/2026-12-16/2148-breeding-designers-with-a-fairer-judge.md) · [Results](../log/2026-12-16/2149-breeding-designers-with-a-fairer-judge-results.md) · [Code](hive.py) · [Numbers](hive.json)

Hive 2.0 bred designers by ranking each one on a single child per generation. That fitness was almost pure luck. The same genome correlated with itself 0.03 across proposal seeds and 0.17 across design worlds. In the breeder's equation that gives h² close to zero. The fix is a fairer breeding judge with nothing else changed: each designer raises 16 children per generation, rotating its design world through the same 4 batch worlds. The grammar, the child budget of 6 trials and the worlds all stay the same.

| Breeding judge (32 lines, 8-seed exam) | Motion | Lines better than published | Memory |
|---|---:|---:|---:|
| One child (published) | .3917 | – | .6879 |
| 16 children | .3741 | 23 of 32 | .6820 |
| 16 children, shuffled credit | .4383 | 9 | .7180 |
| Uniform alternatives | .3708 | 25 | .6861 |

The fairer judge closed 85% of the motion gap to uniform search and edged past it on memory, which was never bred on. The designers it bred lean strongly toward structural edits (gene 3.69 of 4, against 2.12). On the published 8-line exam only 4/8 lines improved, because that exam is itself one seed per fold.

## Hive 3.0: what was tried and what it points to

[Predictions](../log/2026-12-16/2202-hive-3-0-a-menu-from-the-hive-the-choice-from.md) · [Results](../log/2026-12-16/2206-hive-3-0-menu-test-results-and-a-correction.md) · [Code](hive3.py) · [Numbers](hive3.json)

The idea was that the hive hands down its finalists as a menu, and the creature keeps the one that predicts its own life best. That would move choice into the body. The recall errors were rebuilt exactly from Mendel (replay 0.0). Every prediction failed: own choice from the first half of a life lost to the hive's single pick (1.91 against 1.01 mm/s²). Fifteen samples per life are too few for a creature to out-judge a whole other life.

What survived today points to a different Hive 3.0. The hive's limit is evidence per decision, not search. That held three times: breeding on 16 children (23/32 lines), re-judging finalists on more worlds (7/8 lines), and the whole-life judge beating the half-life one. A Hive 3.0 should measure the reliability of each ranking (split-half or seed-repeat among the top contenders) and spend evaluations until the ranking is reliable, before proposing more or handing down a pick. I tested that gate next ([log](../log/2026-12-16/2221-hive-3-0-gate-re-judge-until-the-ranking-is.md), [code](gate.py), [numbers](gate.json)). Both versions failed against plain proposing when candidates come from a wide menu: a reliability gate (11.45 against 9.96 at a budget of 12) and a value-of-information judge (10.88; 9.74 against 9.64 at 24). An unreliable ranking among near-ties is cheap to get wrong, so gating on reliability wastes the budget. A gate can only pay inside a search that concentrates near the top.

The improvement that held, fairer breeding, now runs inside Pandora as the `designer_fair` route: `python -m pandora verify frankenbolt-horizon/designers-fair`.

## What it rests on

The data are the archived Horizon tables (`neighbour-responses.npz`: 32 training and 12 fresh motion worlds, 3 memory lives) and the frozen recursive traces (1,536 motion and 384 memory searches, 5 arms). No new worlds were grown. When this was written, main could not regrow Horizon worlds (missing frankenbolt words, `Tissue.kernel`; [debt item](../debt/tech/2026-12-16-horizon-worlds-cannot-be-regrown-on-main.md)). After PR 430 they regrow exactly (world 9101 matches `designers/exams.json` to 4e-16). The motion worlds in `neighbour-responses.npz` used here are worlds 45801–45812, not 9101–9112. Memory has only 3 lives and 6 judge/exam orders, so its numbers count orders, not independent lives.

    python choosing/test.py --verify
