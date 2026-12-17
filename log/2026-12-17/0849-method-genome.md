# Growing a numerical method from a request

Baseline c2bd3740. Lookup found no exact match for numerical method
genomes. Reuse the paired trace inputs of difference and consult's
grammar. L227 suggests scoring what the hive proposes separately
from what passes. Existing RMSE calculations such as design_school.py
supply a comparison. They do not expose a composable method.

Prediction. A four-stage recipe over signed errors can recover root
mean square error, bias and error spread from distinct examples.
Swapping columns should flip only bias. A constant offset should give
zero spread with nonzero RMSE. Reject swapped or corrupted recipes,
test with unseen rows and reuse saved recipes with the hive unplugged.

## Outcome

Local Qwen chose rmse for the plain-language request and proposed
raw square mean sqrt, which passed. For the two named requests it
proposed center absolute mean sqrt for bias and raw signed mean sqrt
for spread. Both failed. Searching the 36 recipes gave a unique match
for each target on three training examples. Each saved recipe also
passed 27 replay cases and the requested rows. The supplied scalar
references use math.dist, statistics.mean and statistics.pstdev.
Design school's vector norm weights components differently. Use
NumPy on one scalar output as the independent trace comparison.

Three identical errors of 0.1 exposed a rounding failure after the
initial growth. Subtracting the first error before centering restored
exact zero spread. This case is now part of replay. The remaining
checks cover other constants, reversed pairs, signs and multiple
scales. Finite tests leave other inputs unproven, so every request
also checks the supplied rows. The recipes use fixed operations and
trusted targets. Growth cannot invent the definition of a new metric.

Against zero, the leaky funnel's first 18 ticks with pole 0.9 gave
RMSE 0.617739, bias 0.575047 and spread 0.225658. The next 18 ticks
with pole 1 gave 0.849905, 0.849905 and 0 respectively. NumPy agreed.
Reversing columns flipped only bias. A scripted hive choice also
grew bias inside a cold math.floor compilation, returning -0.25
over five compiler examples. This checks integration separately from
the local model's choice. A verified method can persist even when
the outer compilation later fails.

## Reproduce

From the checkout in PowerShell, use a temporary shelf with local Qwen.

    @'
    from tempfile import TemporaryDirectory
    from pathlib import Path
    from library.methods import genome, measure
    from pandora.hive import consult
    with TemporaryDirectory() as folder:
        genome.SHELF = Path(folder)
        for method in (None, "bias", "spread"):
            print(measure([[2,-1],[1,5]], goal="Measure root mean square error",
                          method=method, ask=consult, grow=True))
    '@ | python

Offline replay and tests follow. The first seven modules passed 47
tests before the nested check was added. The first four then passed
23 including that check. Saved compiler and funnel checks also passed.

    python -m pandora methods --verify
    python -m unittest pandora.test_method_genome pandora.test_methods pandora.test_compiler_genome pandora.test_research_toy pandora.test_toy pandora.test_hive pandora.test_pandora
    python -m pandora compiler
    python -m pandora toy volumes/leaky_funnel_probe.py --check
