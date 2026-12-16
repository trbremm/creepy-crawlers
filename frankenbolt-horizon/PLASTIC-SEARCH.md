# What experience does to an explorer's search space

[Prediction](../log/2026-12-16/0000-explorer-deformation.md) · [Mendel](../mendel/plastic_search.py) · [Volume](../volumes/plastic_search.py) · [Pandora](../pandora/plastic_search.py) · [Scores](plastic-search/results.json)

## Inside the explorer

Use the eight [independently evolved explorers](GUILDS.md) unchanged. Keep the evaluator at the arithmetic mean of the two supplied errors. Each explorer now carries a cylinder of the [elastic and plastic shelf material](../hyper_shelf/material.py). Material choices are rows. Structural choices lie around the circumference. These neighbours follow the existing recipe order, a designed prior.

At birth the cylinder radius is .55 and the row spacing is .4. The inherited explorer proposes six different recipes, including the original. Only those six results reach its tissue. Load is tanh of four times the fractional improvement over the original. One panel presses for 160 ms in 10 ms material steps. Signals propagate between sites with finite delay and overlap. Elastic displacement exceeding yield under load changes the resting shape. After each panel the radius scales by exp(−4 × bend) and contact distances are recomputed. The new shape affects the next panel.

A site's sampling weight is its original squared radius divided by its current squared radius. The explorer still chooses which mutations are eligible. Inside that set the original random draw becomes a quantile for the changed distribution. The judge never sees the shape. This score-to-pressure and geometry-to-sampling mapping was designed. No performance is written at an unvisited site by the evaluator.

## What survives

Feed each explorer the 32 development worlds once in their original order. At the midpoint serialize and reload the material, including emitted waves, and check its next panel. After training, transplant only permanent deformation into a new volume. Clear active signals and freeze the shape for measurement. Separately check that a second of silence drains all waves without changing rest.

Use the same realized training pressures for two controls, an elastic sheet without plastic writes and a sheet without incoming waves, including self-return. The latter retains local yielding. Also rotate the final deformation one column, restore it, or use .35 times mean pressure per visited address as an inexpensive substitute for resting displacement. Keep the evaluator, mutation constraints, budget and paired random seeds unchanged. These controls isolate stored information under the learned trajectory. They are not independent adaptive training histories.

## Tests

Movement uses twelve fresh simulated T1 worlds, seeds 13701–13712, with the held-out relative-angle challenge. One world supplies proposal feedback, the other eleven judge the selected recipe. Rotate the feedback world, sixteen paired draws each. The memory replay starts with new tissue and a separate grid. Each fold presents the same design life 32 times with different search seeds. Judge on the other two recorded lives with changed sensory omissions. These are three familiar lives, with no transfer of the movement map. Measurement tables come from the [designer school](DESIGNERS.md). Only search operates over the tables. No cached answer enters a robot.

Loss is mean acceleration error in mm/s². Potential is the lowest exam loss among the six tried, visible only in hindsight. Diversity counts distinct recipes across final searches per line. The eight lines share worlds and the folds overlap.

## Outcome

| What survived into search | Fresh movement | Memory replay |
|---|---:|---:|
| Original explorer | 9.520 | 20.394 |
| Elastic only, after clearing transients | 9.520 | 20.394 |
| Plastic rest | 8.665 | 20.480 |
| Rotate rest by one column | 8.727 | 20.772 |
| Local yield without incoming waves | 8.626 | 20.509 |
| Mean pressure per address | 8.569 | 20.411 |

Plastic rest beat the original on seven of eight movement lines and three of eight memory lines. It changed 1,523 of 1,536 movement candidate sets. The average number of distinct recipes across an entire line shifted from 42 to 41.75. Of 336 movement sites, 54 reached the positive rest cap. The three columns using a surface-relative frame rose from 47.1% to 66.8% of non-founder proposals.

On memory, the best available candidate in each panel averaged 19.774 versus 19.924 originally. The fixed judge returned slightly worse choices overall. This is worth keeping separate from whether exploration improved. Neither outcome establishes a general advantage for full material dynamics. The simple substitute received the same history the adaptive explorer generated.

### Where was the information?

[Rotate the frozen material](explorer_rotation.py) without moving the recipes or changing any score. Across offsets zero through six the mean errors were 8.665, 8.727, 9.568, 11.279, 11.636, 10.800 and 8.932. With four steps of displacement the surface-relative proposals fell to 28.1%. The same amount of deformation can help or hurt depending on where it sits. This post-test check does not establish a privileged circular ordering.

### Reproduce

    python -m pandora verify frankenbolt-horizon/plastic-search
    python frankenbolt-horizon/explorer_rotation.py

The replay regenerates searches from the archived [measurements](explorer-worlds.json). Add --twins to the rotation command to regenerate the movement data with the simulator. The original run set OPENBLAS_NUM_THREADS and MKL_NUM_THREADS to 1. [Material histories](plastic-search/motion-material.json) · [Rotation results](plastic-search/rotations.json)
