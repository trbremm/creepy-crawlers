# Growing the adversary's trace primitives

Baseline 28e9f622. Lookup L210 suggests tracing a change to the first
difference. Reuse the eight previous trace functions as references
and the adversary's existing parameter grids. L227 separates the local
model's proposal from the result of the search.

Prediction. One row selection, multiplicity, value transform and join
grammar can reproduce all eight operations. A trace with a repeated
first pair in the middle and at the end should separate endpoint
trimming from deduplication. Use inputs shorter than the requested
prefix, empty and singleton inputs, repeated rows and large values.
Repeat the previous fault experiments through the grown interpreter.
Reject stale or incorrect genes before running the outer search.

## Outcome

I moved the old eight functions into primitive.reference and kept
their parameter grids. The interpreter composes 51 selectors with
18 join, copy and value plans. No instruction executes model text.
The local Qwen3-1.7B Q8 model proposed append once cap six times and
append once copy twice. Its initial plans matched 0/8. The first
examples shown to the model for truncate and clip were unchanged,
so that prompt alone did not demonstrate their boundary behavior.
Pandora's bounded search supplied the working recipes. The result
does not establish any speedup or improvement from model choice.

The eight saved programs cover truncate, clip, unique, trim, stretch,
shift, echo and loop. Unique drops previously seen pairs. Trim drops
a row only if it is last, already seen and equal to the first. The
singleton survives. Search agreed with 100 examples, and all 168
separate replay cases matched the earlier code. Two false selectors
for clip and shift kept only the first k rows. Both matched all their
search examples because those traces were short. Long replay inputs
caught both mistakes. Several different expressions still agree on
all examples. A recipe's uniqueness is unproven.

The regression suite compares all 8,736 combinations of the 24
operation/strength pairs and traces of length zero through five over
three distinct readings. It also exercises the original adversary
controls with the grown programs, rejects a corrupt selector and
runs the interpreter with the oracle disconnected after validation.
A scripted cold run grows a method, verifier, adversary and the eight
missing primitives before repeating offline. The shared primitive
shelf is independent of the metric shelf. Its examples, grammar,
references and finite grids are hand supplied. Coverage concerns
this paired trace domain only.

## Reproduce

From the repository root in PowerShell, use a temporary primitive
shelf for a fresh local hive run without changing the saved genes.

    @'
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from library.methods import primitive
    from pandora.hive import consult
    with TemporaryDirectory() as folder:
        primitive.SHELF = Path(folder)
        print(primitive.replay(consult))
    '@ | python

Offline checks use the checked-in shelf.

    python -m pandora methods --primitives
    python -m pandora methods --adversaries
    python -m unittest pandora.test_primitive_genome pandora.test_adversary_genome pandora.test_verification_genome pandora.test_method_genome pandora.test_methods pandora.test_compiler_genome pandora.test_research_toy pandora.test_toy pandora.test_hive pandora.test_pandora
    python -m pandora compiler
    python -m pandora toy volumes/leaky_funnel_probe.py --check

All 60 tests passed. Compiler replay and the 183-page site check passed.
