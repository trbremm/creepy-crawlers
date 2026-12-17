# Growing execution rules for the paired trace interpreter

Baseline 0cb6a98c. Lookup found no exact match. Reuse the complete
918-program grammar, L210's long input control, the source operations
and the adversary checks. Preserve the previous interpreter as a teacher.
The live hive proposes traversal, memory and conjunction policy.
Prediction. A table of register comparisons plus stage operations can
recover the execution rules. Recording only selected rows should break
a keep-seen program even if the eight deployed recipes still pass.
Check novel compositions and disconnect the teacher on warm replay.

## Outcome

The live local Qwen3-1.7B Q8 model proposed forward input every on
its first call. The prompt explicitly described preserving input order,
remembering even filtered rows and requiring every condition. This is
evidence of translation into a policy. It does not show the model
independently discovered that policy. Pandora identified the stage
wiring and five register comparisons from the original interpreter's
outputs. A scripted backward accepted any proposal also recovered via
bounded search.

The new runner dispatches on the saved tables. The name of a primitive
only bounds the strength grid. For seen, the first index of the current
pair is less than the position. For matches_first, the first index of
the current pair equals zero. The search has eight control policies,
72 assignments of joins, counts and values, and 50 register comparison
candidates per predicate. It isolates the stages with an empty filter,
then the selectors with an identity stage. It assumes the empty filter
passes and that keep and drop have opposite polarity.

A machine remembering only accepted rows passed all eight reduced
programs on their 168 replay cases. On [(1,7),(1,7)] with keep seen,
the first occurrence is discarded and the second must pass. The
faulty machine discarded both. The fixed digest rejected it. This
control supports testing combinations beyond the deployed shelf.

The reference digest was computed with the 0cb6a98c primitive.run
before moving that function to primitive.teacher. It covers 918
programs on three distinct traces (2,754 results). A separate test
compared every program at strengths 1, 2 and 4 on another trace.
With caches cleared and both the teacher and hive replaced by throwing
stubs, method replay rebuilt the instruction catalogue and checked all
three metrics through the grown interpreter. The primitive mathematical
references, machine registers, traversal loop, arithmetic and digest
are still supplied. This is a bounded paired trace interpreter. The
tests do not establish equivalence for arbitrary programs or inputs.

## Reproduce

From the checkout in PowerShell, grow a disposable genome with the
local hive and compare the fixed answer digest with the old teacher.

    @'
    from tempfile import TemporaryDirectory
    from pathlib import Path
    from library.methods import primitive, interpreter
    from pandora.hive import consult
    with TemporaryDirectory() as folder:
        interpreter.PATH = Path(folder, "trace.json")
        print(interpreter.load(consult))
        assert interpreter.fingerprint(primitive.teacher) == interpreter.EXPECTED
    '@ | python

Offline replay uses the checked-in machine.

    python -m pandora methods --interpreter
    python -m pandora methods --adversaries
    python -m unittest pandora.test_interpreter_genome pandora.test_instruction_genome pandora.test_primitive_genome pandora.test_adversary_genome pandora.test_verification_genome pandora.test_method_genome pandora.test_methods pandora.test_compiler_genome pandora.test_research_toy pandora.test_toy pandora.test_hive pandora.test_pandora
    python -m pandora compiler
    python -m pandora toy volumes/leaky_funnel_probe.py --check

All 69 tests passed. Compiler replay and the 183-page site check passed.
