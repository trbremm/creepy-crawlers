# Growing adversaries for paired trace verification

Baseline 87af9ac9. Lookup L210 suggests tracing an intervention to the
first eligible difference. Reuse the saved laws, numeric references and
fixed control replay. L227 separates the hive choice from what search
finds. Keep fault injection strictly inside the numerical test harness.

Prediction. Deduplication can preserve the repeat law while giving
a wrong answer if just one observation occurs twice. Window length
and saturation faults may also slip past fixed challenge sizes. Search
a bounded space of calculator mutations and trace changes. Require
each mutation to survive the old examples and laws, then fail against
trusted math on both discovery and separately seeded challenge traces.
A correct method must pass. Try an unseen fault variant before claiming
that a witness transfers.

## Outcome

The first growth used truncate, clip and unique. Local Qwen3-1.7B Q8
proposed truncate with shift for each metric. Shifting readings did
not make the trace longer. Search found a 128-row prefix against eight
copies of each pair, a 2^40 cap against a common 2^42 shift, and
deduplication against one extra copy of the first observation. On the
first held trace the extra (0,-7) moved bias from -2.285714 to -2.5.
The deduplicating calculator missed the change. The earlier uniform
repeat test left the relative weights unchanged.

Transfer tests caught retaining the last 145 rows, narrowing large
readings to single precision, and removing only adjacent duplicates.
The tail variant coincidentally gave the right bias on one of three
traces. Dropping the last row when it equalled the first escaped every
probe for all metrics. I added trim and loop to the supplied grammar
and reran growth. The hive suggested truncate with loop for bias and
spread, truncate with echo for RMSE. None of those pairs exposed the
fault. The search found all four pairs including trim with one copy
of the first pair appended at the end. A loop also exposes ordinary
deduplication. Requiring all four probes preserves the adjacent echo.

Final replay rejected all four injected faults and four variants on
each of three metrics. Each passed the previous examples and laws.
Variants were the tail, precision and adjacent cases above plus dropping
the first matching endpoint. The 12 selected fault/metric combinations
also failed on three further traces seeded 98471. This is finite
regression coverage. The model contributed proposals, the bounded
search supplied the working pairs, and the fault primitives, grids,
trace generators and mathematical references were supplied by hand.
No original simulator was shown to contain these faults. All mutations
are local to the test harness.

## Reproduce

From the repository root in PowerShell, grow with local Qwen on a
temporary copy that contains methods and verifiers only.

    @'
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from shutil import copyfile, copytree
    from library.methods import genome
    from pandora.hive import consult
    with TemporaryDirectory() as folder:
        for path in genome.SHELF.glob("*.json"):
            copyfile(path, Path(folder, path.name))
        copytree(genome.SHELF / "verification", Path(folder, "verification"))
        genome.SHELF = Path(folder)
        print(genome.replay(consult, report="adversaries"))
    '@ | python

Offline replay includes the scripted nested compiler, method,
verifier and adversary request. To reproduce the first miss omit
the loop probe and test trim against the remaining three probes.

    python -m pandora methods --adversaries
    python -m unittest pandora.test_adversary_genome pandora.test_verification_genome pandora.test_method_genome pandora.test_methods pandora.test_compiler_genome pandora.test_research_toy pandora.test_toy pandora.test_hive pandora.test_pandora
    python -m pandora compiler
    python -m pandora toy volumes/leaky_funnel_probe.py --check

All 55 tests passed. Compiler replay and the 183-page site check passed.
