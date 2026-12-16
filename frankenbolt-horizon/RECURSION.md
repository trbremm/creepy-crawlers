# What survived five rejected possibilities?

[Prediction](../log/2026-12-16/0000-recursive-crossings.md) · [Mendel](../mendel/recursive_cross.py) · [Recurrent grid](../volumes/recursive_cross.py) · [School](../pandora/recursive_cross.py) · [Results](recursive/results.json) · [Matched cut audit](recursive_audit.py)

## Round six

Movement line 0, world 45802, draw 0. Start with recipe 20 as incumbent. Each number is the row-major address of a recipe in the six by seven grid.

| Round | Proposed | Same history with older grid ancestry cut | Chosen so far |
|---:|---:|---:|---:|
| 1 | 14 | 14 | 20 |
| 2 | 6 | 6 | 20 |
| 3 | 34 | 34 | 20 |
| 4 | 33 | 30 | 20 |
| 5 | 28 | 28 | 20 |
| 6 | 40 | 31 | 40 |
| 7 | 5 | 41 | 40 |
| 8 | 32 | 32 | 40 |

Recipe 40 is (5,5), the same recipe found in a different draw of the [one-step study](CROSSING.md). It was new to this explorer's recorded experience. At round six the cut candidate would have lost to the incumbent. Held-out error fell from 11.921 to 10.790 mm/s². The other five proposals had lost every vote. The independent forgetting, one-step and scrambled runs kept 20 throughout. This illustration was selected after scoring. It demonstrates dependence on older patterns collectively, without establishing that every rejection was indispensable.

## Experiment

Start from the same five trials and graph in each archived panel. Cross the two original source neighbourhoods as before. Each field contains the two material-by-structure outer products added together. Store its whole normalized grid, including unchosen cells. Trial the highest eligible cell and update links from the new response paired with all earlier tried responses once. The next left source is the new recipe's learned neighbourhood mixed equally with the previous grid. The right source is the strongest tested, nonadjacent site with links. Recross their marginal fields. Reset the grid when no eligible positive peak exists. This is a designed coincidence model. Reducing the grid to row and column marginals at the next crossing loses some two-dimensional structure.

Run eight additional distinct trials in all arms. The equal-weight judge keeps the best design-world score so far. The score for evaluation comes from the other worlds only. All arms retain observed responses and update their own graphs. Forgetting removes only the field. One-step retains the preceding field computed without its ancestors. Scrambling permutes the field's cells before every reuse. Uniform samples an unused cell. The matched cut additionally recomputes a single decision on the full run's exact history with only its immediately preceding unblended field. A changed proposal after this intervention is evidence of deeper dependence. A long unbroken chain by itself is insufficient.

## Equal budgets

Mean selected error in mm/s². Lower is better. Average excludes the five-trial starting point and weights rounds 1–8 equally.

| Method | Movement final | Movement average | Memory final | Memory average |
|---|---:|---:|---:|---:|
| Recursive | 9.740 | 9.971 | 20.333 | 20.329 |
| Forget grid | 9.758 | 9.983 | 20.247 | 20.307 |
| One generation | 9.742 | 9.968 | 20.274 | 20.317 |
| Scrambled | 9.683 | 9.947 | 20.252 | 20.298 |
| Uniform | 9.839 | 10.051 | 20.269 | 20.330 |

The recursive run started at 10.528 and 20.568. Movement improved each round. Memory reached 20.274 at round six then worsened despite improving design scores. At round eight the best available memory candidate averaged 19.263, better than every control in hindsight. The judge selected the worst mean of the five arms. The declared cumulative advantage failed in both domains.

| Effect of older ancestry on identical histories | Movement | Source memory |
|---|---:|---:|
| Proposals changed | 1,611 | 312 |
| New to explorer | 588 | 59 |
| Distinct new addresses across runs | 34 | 13 |
| New and immediately selected | 105 | 9 |
| New and still selected at round eight | 85 | 6 |
| Of those, better than the cut decision at discovery | 71 | 1 |

Across all changed proposals, the judge improved versus the local cut 172 times and worsened 128 times on movement, with 1,311 ties. On memory it improved 16 times and worsened 47 times, with 249 ties. These are repeated events across 1,536 movement and 384 memory searches sharing archived worlds. The experiment creates new combinations within a finite menu. It does not create new genome operations or demonstrate indefinite compounding.

## Replay

    python -m pandora verify frankenbolt-horizon/recursive
    python frankenbolt-horizon/recursive_audit.py

[Movement traces](recursive/motion-traces.json) · [Memory traces](recursive/memory-traces.json). Draw zero of every line and fold includes all recursive fields, plus midpoint reload checks. First proposals match the previous study. No physical commands or live LLM decisions.
