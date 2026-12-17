# Growing verification genomes for paired traces

Baseline 62fbaa18. Lookup L210 suggests tracing an intervention to its
actual effect and L227 separating proposals from survivors. Reuse the
paired-error interpreter and its independent references. Keep the 3
training and 27 replay examples as controls.

Prediction. A calculator that truncates at 41 rows or converts large
coordinates to single precision before subtraction can survive the
current suite (apply the precision change only at large magnitudes).
A generated relation between two measurements can expose both faults.
Use separate rows to discover and challenge laws. Check whether a
second fault per family is caught on rows unseen by the search. Record
the local hive's initial proposal separately from the verified laws.

## Outcome

The first local Qwen3-1.7B Q8 run proposed swap twice for every
metric. A second cold run offered one revision using actual paired
measurements after a miss. It chose swap twice again and kept twice
on all three revisions. Hive proposals and revisions scored 0/3
each. The exhaustive fallback found the accepted checks. These runs
show no improvement from the revision prompt.

The 24 possible relations per metric yielded six laws for bias, five
for RMSE and six for spread. Exchanging columns negates bias and
preserves the other two. Adding 3 only to observed readings adds 3
to bias and preserves spread. The effect on RMSE varies. No candidate
effect survived there. Discovery and replay use different seeds and
lengths. All values are multiples of one eighth so the common shift
of 2**35 preserves the differences in double precision.

All four faulty calculators passed the earlier 3+27 cases for all
three recipes. Duplicating each pair exposed truncation to the first
41 or last 43 rows. Translating both columns exposed a switch to
single precision above the magnitude threshold and clipping above
2**31. All 12 injected combinations failed the new checks. A control
identical to the trusted reference survived, forcing rejection of
the verifier with no shelf writes. The auditor rejects deleted or
changed laws. Its trusted math, comparison tolerance, fault models,
transforms and deterministic cases remain supplied. Finite tests
cannot prove correctness beyond these inputs.

## Reproduce

For cold growth with the local hive, copy just the three method
genomes into a disposable shelf. No user traces or model files are
needed in that shelf.

    @'
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from shutil import copyfile
    from library.methods import genome
    from pandora.hive import consult
    with TemporaryDirectory() as folder:
        for path in genome.SHELF.glob("*.json"):
            copyfile(path, Path(folder, path.name))
        genome.SHELF = Path(folder)
        print(genome.replay(consult, report=True))
    '@ | python

Offline replay, 52 tests, and the 183-page site check passed. The
nested compiler → method → verifier test uses scripted choices.

    python -m pandora methods --laws
    python -m pandora methods --verify
    python -m unittest pandora.test_verification_genome pandora.test_method_genome pandora.test_methods pandora.test_compiler_genome pandora.test_research_toy pandora.test_toy pandora.test_hive pandora.test_pandora
    python -m pandora compiler
    python -m pandora toy volumes/leaky_funnel_probe.py --check
