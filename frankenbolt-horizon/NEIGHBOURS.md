# Can experience decide which designs are neighbours?

[Prediction](../log/2026-12-16/0000-explorer-neighbours.md) · [Recipe](../mendel/neighbours.py) · [Graph](../volumes/neighbours.py) · [Experiment](../pandora/neighbours.py) · [Results](neighbours/results.json)

## What changes

The old plastic cylinder remembers which addresses brought good scores. The new explorer also grows a directed graph. A link changes how likely an eligible neighbour is to be tried next. A connection can appear or disappear even while both addresses keep the same coordinates.

Every explorer starts without links. For each of its six-recipe panels, only responses from recipes tested together reach the graph. Every pair accumulates the running mean of squared component differences. Each site keeps its three closest co-observed sites and prunes the displaced ones. Ties use fixed random priorities. The number of links, similarity rule and sampling gain are supplied by design. Which links survive is learned. No ancestry, recipe coordinates, correctness, target or exam signal enters the similarity update.

During proposal, a surviving link from the best candidate so far multiplies a neighbour's aperture by four. The existing mutation and eligibility rules remain. The ordinary material still responds to scores, and the equal-weight evaluator still selects among six proposals. Consequently grades can affect which pairs get observed. The topology is a second route through the design space. It does not change the propagation kernel inside the original cylinder.

## What counts as a response

- **Movement.** For each descendant take its predicted two-axis acceleration in four shared movement and drift combinations on each of two surfaces. The 16 numbers are predictions at 100 ms. They come from live volumetric prediction trials, before comparison with the target. They are neither physical paths nor motor commands.
- **Source memory.** Take recalled vectors at both faces for the same 30 cues under complete and oldest-sample-missing conditions. A separate graph is built from one recorded life in each fold. Test on the other two lives under complete and different missing-sample conditions. Each fold repeats the same design life 32 times with different searches. No transfer of motion links to memory.

[Regeneration](neighbour_responses.py) checks that the original training and memory scores are recovered. Movement learns on the 32 earlier development worlds and is scored on twelve fresh worlds 45801–45812 with rotated relative angles. The graph and material stop changing at evaluation. Each fresh world supplies feedback in turn and the other eleven judge the winner. Eight lineages, 16 search draws per fold. Trials share data. The memory experiment reuses familiar recordings.

## Comparisons

After learning, hold the resting shape fixed. Cut the links, use the three nearest original cylinder coordinates, draw random links among co-observed alternatives, reassign the learned network to different visited addresses, or build links by scalar score similarity from exactly the same observations. Preserve outgoing counts except for the cut. Replay the original map and require identical choices. The old plastic-search comparison separately restores its own archived resting shape. It includes a different search history.

For each map, report the mean across directed links of the RMS component difference in the two linked descendants' unseen outputs. This is separate from the error of the recipe ultimately chosen. Potential is the best held-out error in the proposed set, visible only to the evaluator in hindsight. All numbers use mm/s². Do not compare component distances directly to the vector error scores.

## Outcome

Across eight movement explorers the graph retained 684 directed edges, pruned 444 during growth and placed 585 of the final links outside the original three-neighbour set. On average 28.5 of 42 sites were visited. In line 7 the mixed, decaying, second-harmonic recipe (0,6) and the mixed, fully retaining, first-harmonic recipe (3,5) met four times and linked in both directions. Their unseen response distance was 3.201 mm/s². They occupy different rows and columns. This example was selected after scoring.

| Map | Motion separation | Memory separation | Motion selection error | Memory selection error |
|---|---:|---:|---:|---:|
| Learned responses | 8.476 | 8.235 | 10.200 | 20.426 |
| Scalar grades | 10.350 | 10.889 | 10.188 | 20.540 |
| Original coordinates | 6.145 | 10.408 | 10.226 | 20.410 |
| Random among co-observed | 14.060 | 12.435 | 10.111 | 20.527 |
| Relabel learned links | 13.134 | 12.264 | 10.116 | 20.450 |
| Cut links, keep deformation | — | — | 10.166 | 20.450 |
| Earlier plastic history | — | — | 10.297 | 20.480 |

The edge cut changed 1,019 of 1,536 movement panels and 249 of 384 memory panels. The learned map beat the cut on three of eight motion lines and five of eight memory lines. The best available movement error rose from 9.841 to 9.880 when following neighbours. This rule for using the map has no consistent search benefit.

## Who had the opportunity to meet?

The original coordinates can connect to recipes that have never met. Restrict that map to co-observed pairs in a post-test diagnostic. Its separation becomes 11.404 for movement and 11.085 for memory. Learned links now beat this matched fixed comparison on both. Using the exams in hindsight, the best possible three partners among co-observed recipes give 7.941 and 8.115. Removing that restriction gives 2.564 and 6.233. These bounds are diagnostic only. The bigger gap in movement concerns which recipes meet in the first place.

A useful next test would reserve one trial for a design outside the known neighbourhood of the incumbent. Keep the six-trial budget and compare with spending that trial on a neighbour or a uniform draw.

## Replay

    python -m pandora verify frankenbolt-horizon/neighbours
    python frankenbolt-horizon/neighbour_audit.py

The replay uses [archived response vectors](neighbour-responses.npz). The audit reconstructs all links and pruning decisions, checks an equal-grade reversal and calculates the opportunity bounds. Run python frankenbolt-horizon/neighbour_responses.py for the slower regeneration of the response bank. [Movement graphs](neighbours/motion-graphs.json) · [Memory graphs](neighbours/memory-graphs.json) · [Search results](neighbours/results.json)
