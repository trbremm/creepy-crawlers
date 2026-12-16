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

**Memory: the judge is not noisy. Each life has its own best.** I predicted that a second life would cut memory regret. It made it worse in all five arms (ratio 1.27 to 1.34; over the whole menu, 1.51 → 1.93). Why:

- Within its own life, the design judge is nearly perfect. On the recursive sets, its regret on that life's own exam masks is 0.001 to 0.010 mm/s², against 1.26 to 1.40 across lives.
- Over the whole menu, each life's judge picks that life's own best recipe: 13, 1 and 10. The three lives want three different recipes.
- Among the top 8 recipes, rankings agree within a life (correlation 0.92 to 0.99) but barely between lives (0.12, 0.32, 0.40).

The memory exam asks for a recipe chosen on one life to serve two others, and the menu has no shared best. Adding a life's opinion only mixes in a third preference. This is a matter of individuality, not noise. A creature that chooses its memory recipe from its own experience would close this gap. A designer choosing offline for other lives cannot.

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

## What it rests on

The data are the archived Horizon tables (`neighbour-responses.npz`: 32 training and 12 fresh motion worlds, 3 memory lives) and the frozen recursive traces (1,536 motion and 384 memory searches, 5 arms). No new worlds were grown. At 50352ac6 the study could not regrow Horizon worlds: the frankenbolt words are missing from `genome/words.json`, `Tissue.kernel` clashes ([debt item](../debt/tech/)), and torch cannot be installed here. The integration restored the words and spatial kernel. These results still use the archived tables. Memory has only 3 lives and 6 judge/exam orders, so its numbers count orders, not independent lives.

    python choosing/test.py --verify
