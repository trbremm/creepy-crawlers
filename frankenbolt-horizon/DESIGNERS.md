# Hive 2.0 experiment · a genome for the designer

[Prediction](../log/2026-12-16/0000-designer-genomes.md) · [Mendel grammar](../mendel/designer.py) · [Pandora experiment](../pandora/designer.py) · [Frozen strategies](designers/frozen.json) · [Results](designers/results.json) · [Ancestry check](bloodlines.py)

Can the ability to search for a good brain be inherited? This is one proposed offline branch of the hive. The existing hive stays in place. The designers are small search procedures. No language model runs in a creature or decides which experimental result to keep.

## Two genomes, two clocks

The designer inherits six choices. Its child receives an ordinary validated creature recipe. No learned material from a parent or sibling crosses the boundary.

| Designer gene | Operation |
|---|---|
| structure | Chance of changing anatomy versus material on a single-axis edit, in quarters |
| leap | Chance of sampling any remaining combination, in quarters |
| patience | Revisit the best tested candidate after 1, 2 or 5 proposals |
| explore | Chance of branching from a previously tested sibling, in quarters |
| risk | Fraction of the design score assigned to the difficult condition |
| economy | Penalty on added junction coefficients, divided by 240 |

Every designer starts at the same founder in its school. It sees two error measures and a size cost for six distinct tested recipes including the founder. It returns one child. Pandora then scores that child in three other worlds. Only this second score affects breeding. No cost penalty is imposed by the external judge. The meaning and range of each gene, search budget, mutation law and selection rule are supplied by design.

Eight lines start with 16 random genomes each. At each of seven transitions two elites survive. Fourteen offspring each inherit loci independently from two distinct members of the top six and mutate one locus to a different allele. The parallel control uses identical initial populations and permutes credit before ranking. One random stream for proposals is shared within a line and generation. A fresh seed changes the search trajectory each generation. The top ranked individual of generation eight is frozen, even if an earlier one looked better.

## The schools

- **Movement.** Six material choices crossed with seven correction structures from Horizon I. Worlds 8001–8032 supply eight successive groups of four. One design world and three exam worlds per generation, with ordinary and limited traction in each. Fresh seeds 9101–9112 enter only after freezing. The two withheld drift directions rotate 45 degrees in this final test. Each world takes a turn as design feedback while the other eleven judge the child.
- **Memory.** Switch the entire grid to five frequencies by four contact spans from Horizon II. Use three recorded fine lives, seeds 11, 29 and 47. Design on one life with full context and the oldest sample missing. Judge on the other two lives with full context and one of the five other positions missing. Rotate the design life. Use continuous error over both imagined and sensed vectors. All recipes have the same nominal tissue size. This is cross-task transfer to familiar lab replays. The designer never saw them during breeding.

The runner computes deterministic trial tables once per recipe and world so equally situated siblings can share experimental measurements. The designer receives just the six measurements it requests. The underlying volumes start empty and learn in each world. The tables never supply live behaviour. Motion uses the same operational test as [Horizon I](DESIGN-SCHOOL.md), memory uses the resting material of [oriented tissue](ORIENTATION.md). Only isolated prediction and recall ports are scored.

For each school average the two component errors with equal weight. Machine-readable losses divide by 0.03 m/s². The fixed balanced strategy uses single-axis edits, keeps the best incumbent and values both conditions equally. The random strategy samples the remaining five candidates uniformly without replacement, then returns the best on the design world. The founder comparison is one unevolved designer per line. All lines share test data. Report paired line wins without treating overlapping test folds as independent lives.

## Outcome

Mean of the two error measures in m/s², lower is better. These are averages of per-world root errors.

| Frozen search policy | Movement | Source memory |
|---|---:|---:|
| Evolved | .011907 | .020523 |
| Shuffled reproductive credit | .013532 | .021387 |
| Unevolved sample | .012411 | .021742 |
| Fixed balanced | .012916 | .020435 |
| Uniform alternatives, then choose | .010982 | .020414 |

Correct reproductive credit beat shuffled credit in six of eight paired lines in each school. Average error fell 12.01% on movement and 4.04% on memory relative to shuffled breeding. Uniform search still won on both means. The proposed structural bias weakened from 1.94 to 1.74 quarters in the final populations. The chance of an unrestricted leap rose from 2.22 to 2.66 quarters. These are descriptive changes in a small set of related populations.

### Did the designer miss the idea or choose the wrong one?

After freezing and scoring, look up the best true exam loss among the six recipes each designer tried. Subtract that from the chosen loss. This hindsight comparison never influences search.

| Task and procedure | Best sampled | Extra error from choice |
|---|---:|---:|
| Motion, evolved | .011768 | .000139 |
| Motion, uniform | .010711 | .000271 |
| Memory, evolved | .020349 | .000174 |
| Memory, uniform | .019881 | .000533 |

The evolved procedures left less error on the table within their own sets, but the uniform procedure sampled better sets. Easier sets can also have smaller gaps. To test judging ability specifically, give all designers the same six candidates. Then hold the judge fixed and breed only the proposal mechanism. This is a new prediction, not a result of this experiment.

### Replay in PowerShell

    $env:OPENBLAS_NUM_THREADS="1"
    $env:MKL_NUM_THREADS="1"
    python -m pandora verify frankenbolt-horizon/designers
    python frankenbolt-horizon/bloodlines.py

[Development measurements](designers/development.json) · [Final exams](designers/exams.json) · [Every motion proposal](designers/motion.json) · [Every memory proposal](designers/memory.json) · [Lineage](designers/lineage.json)
