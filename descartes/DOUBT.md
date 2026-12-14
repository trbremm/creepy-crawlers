# When to question a memory

From the repository root, use Python with NumPy. These commands run the circuit again.

```powershell
python -m descartes.play switch
python -m descartes.play cut
python -m descartes.play echo --policy active
python -m descartes.play echo
python -m descartes.play echo --lag 0
```

The bar marks a hidden intervention. Change --row 0 to another trial up to 255, --tick 57 to the time you want, or --seed 11 to 29 or 47. H holds, W queues a write, R resets, B does both. A ! marks a private random choice. L and R show which screen passes the reporting threshold. A dot means neither passed and ? means both passed.

Watch trial 0. With continuous planning the rhythm produces 010101. A copy two ticks late looks exactly right. Let the learner choose when to break rhythm and the two traces separate. An instantaneous copy can still match every experiment.

## What changed

The [earlier tracker](tracking.py) forgot observations at age 32. The [new learner](belief.py) fits two anonymous regimes from commands and screen histories. Each regime has a conditional distribution for the visible bit. The state whose predictions vary more with command is interpreted as responsive. The learner estimates the chance of changing regime. At runtime a forward probability incorporates each new observation. A single shared model runs separately on each side.

[Planning](questions.py) ranks two-command plans by expected information about each regime, using a probability grid spaced by .01. It executes only the first command. The alternative is a uniform random command. The [final policy](sustained.py) learns when to use that alternative. It compares the lower of the two screen probabilities to a learned cutoff of .10, .10 or .15. The separate .90 reporting threshold came from a development sweep. A learner can therefore investigate well before making a second claim.

The two regimes, local features, orientation rule, two action options, information objective, private randomness, and reward for keeping one consistent answer are human choices. Training never scores which side is correct. The reward can favor a consistent mistake, so separate tests measure correctness against hidden wiring. The probability describes the fitted model. It is not a guarantee of control. This is a local simulated memory experiment.

## What held up

All three starts used the same evaluation worlds. Counts below are per start. The earlier 256 worlds were reused during development.

| Observation | Result |
|---|---|
| Median first unique new side on the original trials | 19 ticks before, 7, 6, 7 now |
| Median on 1,024 fresh trials | 6, 6, 7 ticks |
| Unique new side at sample 32, fresh | 1,021, 1,019, 1,022 |
| Original side still recognized with no change at sample 32 | 1,024 each |
| Any report over samples 32 through 41 after disconnection | 33, 29, 32 trials. None held the same unique side throughout |
| Ten consecutive correct samples during a two-tick echo, separate 512 trials | 496, 501, 488 live versus 95, 104, 65 using commands exchanged with unaffected trials |

The exchange preserves the command budget across the two groups. Replaying a different animal that also experienced an echo often worked well. The evidence supports directing extra probes to affected trials. It does not show that every probe must be timed to an individual trace. Continuous random commands also handled echoes well, at the cost of abandoning planned actions.

## Reproduce the path

Each module below runs with python -m descartes.NAME. For a module with train and test, train prints a candidate checkpoint to standard output. Test reads the stored checkpoint. No run overwrites the evidence. Run python -m unittest descartes.test_doubt volumes.test_memory_classes for checks.

| Module and arguments | Evidence |
|---|---|
| belief train / test | [Model](beliefs.json) and [failure at .97](belief_run.json) |
| thresholds | [Selection on old worlds](thresholds.json) |
| questions | [Action planning and tape swaps](questions.json) |
| echo | [Failure of periodic questioning](echo.json) |
| policy train / test | [Recurrent candidates](policy.json) and [three outcomes](policy_run.json) |
| gate train / test | [Single-tick objective](gates.json) and [intermittent errors](gate_run.json) |
| sustained train / test | [Final cutoffs](sustained.json) and [hidden echo episodes](sustained_run.json) |
| timing train / test | [Rate controls](timing_weights.json) and [final switch trials](timing.json) |

[Prediction log and causal checks](../log/2026-12-14/1113-descartes-checks-where-the-timing-comes-from.md). The learned rate influences how strongly previous evidence carries over. Increasing it pulls both high and low support toward one half. It did not monotonically improve switching. The experiment establishes adaptive attribution for this latch and the tested alternatives. A perfect copy leaves physical ownership unresolved.
