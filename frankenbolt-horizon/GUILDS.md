# Hive 2.0 · Separate exploration and judgement

[Prediction](../log/2026-12-16/0000-hive-guilds.md) · [Genomes](../mendel/guilds.py) · [School](../pandora/guilds.py) · [Frozen pairs](guilds/frozen.json) · [Results](guilds/results.json) · [Audit](guild_audit.py)

The prediction that coevolution would beat both independent training and uniform search failed. Keep the two roles separable. The stronger proposal strategy was useful even with the simplest judge.

## What evolved

Eight matched lines each start with 16 explorers and 16 judges. Eight generations use the [first designer school's](DESIGNERS.md) 32 development worlds in groups of four. A six-candidate panel always includes the original brain. Explorers can change which axis to edit, jump, revisit, vary patience and favour underrepresented values. They see the equal mean of two development errors when choosing an anchor. Judges see only panel feedback and can weight difficult conditions, the worse error and added material cost. They never see exam scores during choice.

- Independent explorers breed on the best exam score in their panel. Independent judges breed on their excess error over the best available candidate across 16 shared uniform panels.
- Coevolving explorers split fitness equally between potential and realized mean error across all contemporary judges. Judges split their excess-error assessment equally between the common panels and all contemporary explorer panels. The two populations interact each generation. No permanent couples are imposed.
- Shuffled breeding uses the same interacting rules with credit randomly reassigned within each role.

Two elites survive and fourteen children inherit from two distinct top-six parents with a single mutation per birth. The final top-ranked pair per line is frozen before access to exams. All trials use the same six-recipe budget per final decision. Breeding costs differ from the original single population. Precomputed measurements from validated volume trials are shared by all arms. No cached answer enters a creature.

## Tests

Mean acceleration prediction or reconstruction error in mm/s². Lower is better. The new movement table uses twelve new simulated worlds 12401–12412 with the relative-angle challenge. For each draw, one world supplies design feedback and the remaining eleven score the choice. Sixteen proposal draws per fold and line. The other columns reuse previous exams with fresh proposal draws. The three memory lives are a secondary transfer check. Repeated folds and lines share data.

| Procedure | Fresh motion | Earlier motion | Memory |
|---|---:|---:|---:|
| Original combined genome | 11.133 | 11.800 | 20.696 |
| Shuffled reproductive credit | 11.594 | 12.296 | 20.788 |
| Uniform alternatives and equal weights | 10.465 | 10.988 | 20.593 |
| Independently evolved roles | 10.290 | 10.845 | 20.515 |
| Coevolved roles | 10.471 | 11.018 | 20.698 |
| Coevolved explorer with next line's judge | 10.465 | 11.012 | 20.667 |

The independent pair beat uniform on six of eight fresh lines. The mean advantage was 1.67%. Coevolution also beat uniform on six lines but lost narrowly on the mean. No reliable partner advantage is apparent.

## Who helped?

Post-test diagnostic on fresh motion. Freeze each panel and change only the judge. Each row gives the same six choices to all columns. The diagonal must reproduce each line's primary results.

| Explorer | Equal weight | Independent judge | Coevolved judge |
|---|---:|---:|---:|
| Uniform | 10.465 | 10.521 | 10.569 |
| Independent | **10.227** | 10.290 | 10.355 |
| Coevolved | 10.352 | 10.429 | 10.471 |

Equal weights win within all three rows. The independent explorer with equal weights is a candidate for another test. Its advantage was found after examining the scores. Keep the uniform baseline and test the frozen combination on a genuinely different family before promotion. This school provides evidence about proposal and ranking rules. It does not show improved robot behaviour.

## Replay

    python -m pandora verify frankenbolt-horizon/guilds
    python frankenbolt-horizon/guild_audit.py

The first command replays all breeding and exams from stored [fresh measurements](guild-worlds.json) and the original designer tables. The second audits lineage and the post-test matrix. Add --twins to regenerate the fresh table with the physical simulator. The original generation used OPENBLAS_NUM_THREADS and MKL_NUM_THREADS set to 1.
