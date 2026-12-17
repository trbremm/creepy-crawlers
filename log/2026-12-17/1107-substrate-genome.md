# Growing a scalar substrate for the paired trace machine

Baseline a826c5cc. Lookup found no exact match. Reuse L18's finite
grid and distinct cost counts, L45's unused compositions and the old
interpreter's pinned digest. Keep the existing trace traversal and
memory model. Search scalar operations underneath the decoder.

Prediction. Addition, strict order and conditional selection should
suffice for finite ordered numbers and the two-input Boolean tables.
Dropping selection should break minimum or Boolean composition.
Check all gate subsets, compare ties of different numeric types and
the signs of zeros, and replay with the old executor disabled. A
smaller vocabulary could require more gate evaluations. No assumption
of faster execution. This is a numerical tool experiment.

## Outcome

The live Qwen3-1.7B Q8 hive suggested removing select. This is feasible
when starting with all eight types. The smallest solutions without
select require five types. Pandora enumerated all 256 subsets, found
38 viable and only one of size three. It kept add, less and select.
Dropping add loses sum. Dropping less loses order, equality and
minimum. Dropping select loses both Boolean folds, Boolean equivalence,
numeric equality and minimum. The hive suggested a local deletion,
and exhaustive search supplied the final result.

The scalar grammar supplies two numeric or two Boolean inputs, Boolean
constants, gates and wiring. Numeric order uses three cases (less, equal,
greater). Boolean composition covers four assignments. Closure retains
the shortest tree for each truth table. Numeric outputs can add, take
the minimum or select one original input. The guarantee is restricted
to this grammar on finite ordered values. It says nothing about a
universal minimum for a computer. Python supplies the scalar operations,
typed values, control flow, iteration, indexing, storage and buffers.
Existing code still provides the independent references.

Each viable set passed independent Boolean and numeric controls on all
four Boolean pairs and 121 numeric pairs. A deliberately reversed tie
choice preserved numeric equality but returned positive zero for a
first input of negative zero. Checking representation rejected it.
All 918 programs at three strengths agreed with the original executor
on a mixed numeric trace. With caches cleared and the previous executor,
teacher and hive replaced by throwing stubs, the shelf replayed all
three metrics. A scripted cold run grew both missing layers and checked
corrupt and missing genomes. The live model was used for the committed
scalar proposal.

## Cost

The seven expression trees total 12 gate occurrences with three types
versus 8 with the full menu. Each count is a static sum, excluding loop
iterations. In six local rotations during the test run, median times
for 2,754 results including serialization and hashing were 65.25 ms
for the previous executor, 94.95 ms for full-menu circuits and 110.1 ms
for the compact basis. All matched the fixed digest. Times varied and
these are descriptive observations under shared load.

## Reproduce

From the checkout in PowerShell, grow with local Qwen on a temporary
shelf and time the three execution paths.

    @'
    from functools import partial
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from time import perf_counter
    from statistics import median
    from library.methods import substrate as s, interpreter as i
    from pandora.hive import consult
    with TemporaryDirectory() as folder:
        s.PATH = Path(folder, "trace.json")
        print(s.load(consult))
        m = i.load()
        full = s.Engine(dict(circuits=s.solve(s.GATES)))
        runs = [("original", i.baseline), ("full", full.execute), ("basis", s.engine().execute)]
        times = {n: [] for n, _ in runs}
        for j in range(6):
            for name, run in runs[j%3:] + runs[:j%3]:
                start = perf_counter()
                assert i.fingerprint(partial(run, m)) == i.EXPECTED
                times[name].append(round(1e3*(perf_counter()-start), 1))
        print({n: median(t) for n, t in times.items()})
    '@ | python

Offline replay follows.

    python -m pandora methods --substrate
    python -m pandora methods --verify
    python -m unittest pandora.test_substrate_genome pandora.test_interpreter_genome pandora.test_instruction_genome pandora.test_primitive_genome pandora.test_adversary_genome pandora.test_verification_genome pandora.test_method_genome pandora.test_methods pandora.test_compiler_genome pandora.test_research_toy pandora.test_toy pandora.test_hive pandora.test_pandora
    python -m pandora compiler
    python -m pandora toy volumes/leaky_funnel_probe.py --check

All 74 tests passed. Compiler replay and the 183-page site check passed.
