# What happens after D?

[Prediction](../log/2026-12-16/0000-t1-after-d.md) | [Experiment](../pandora/after_d.py) | [Results](results.json) | [Every continuation](tails.json) | [Long pair](long.json)

The 96 earlier joint chains received only the original A cue. All five previously recorded outputs matched exactly before extending the run. The same learned material ran for 1,024 steps after the third successor, with no new learning or input. Of the 96, 66 correctly reproduced all three taught successors. Those 66 are the basis for the main counts. The memories are vectors of simulated harmonic interactions. Letters indicate their nearest matches, with a tie threshold of 1e-12.

## Same experiences, different paths

Seed 11, second window, the pair selected in the preceding experiment. The [long test](../pandora/after_d_long.py) reproduces the first 1,024 vectors and follows both for 8,192 steps after D.

    A B C D | C A B C D C B A A B D B B D B D ...
    A C B D | B D D B B B B B B B B B B B B B ...

In the first copy A was nearest 2,151 times, B 2,341, C 2,186 and D 1,514. The second settled into a fixed state nearest B. Its final vector still differed from B by 53% of B's norm. A label is a coarse description of a continuous state.

At each step a shadow trace was advanced alongside the unmodified copy. Measure the change in separation and restore the small original separation along the resulting direction. After 1,024 warm-up steps, mean log growth per step was +0.200 versus -0.341. Both initial distances (1e-6 and 1e-8) agreed. Every block of 1,024 steps gave the same sign within a copy. This is finite-run sensitivity evidence, not proof of mathematical chaos.

## The 66 successful sequences

| Final trace | Count |
|---|---:|
| Fixed | 24 |
| Repeating, periods 2 to 20 | 19 |
| No matching period through 64 | 23 |

A match requires every one of the final 128 recurrent states within Euclidean distance 1e-7 of the corresponding earlier state. Seven apparently repeating letter patterns had no matching state period through 64. No trace went quiet. The 24 fixed points were nearest A in 4 cases, B in 8, C in 5 and D in 7.

Across 27 windows where both orders succeeded, forcing the identical exact D pattern into both copies still gave different next letters in 21 pairs. Their learned links differed. A perturbation of 1e-8 toward A produced a separation above 0.1 within 128 steps in 15 of 66 cases. Fourteen were in the unresolved group.

The first untaught projection had median strength 16.6% of the typical taught projection. Minimum raw strength anywhere after D among successful runs was 0.0051, above the 1e-12 normalization floor. The material routinely amplifies weak signals and has no learned stop. This says little about whether those continuations are useful or intentional.

These are overlapping windows from three earlier simulated T1 histories. No physical commands. The saved files use zero-based window numbers and order 0 for ABCD, 1 for ACBD. Each compressed trace includes the 1,024 vectors, raw strengths and two comparison distances.

    python -m pandora verify frankenbolt-after-d
    python -m pandora.after_d_long
