# Growing a smaller instruction set

Baseline f77b4f4d. Lookup L210 suggests keeping long inputs that
exposed the false prefix shortcut. Reuse the primitive grammar,
independent references and saved programs. Count distinct tokens
in selectors and stages, and separately count total program tokens.
Exclude names, protocol versions and model proposals from both counts.

Prediction. All may be removable because the first row cannot have
been seen earlier. A drop filter could therefore preserve every row.
That should cost more program tokens. Test all subsets of the original
vocabulary by enumerating the programs they can express, check each
single deletion and replay all eight operations. If another deletion
survives, record which witnesses changed the lower bound. Keep the
interpreter, grammar and strength grids fixed. Test longer and unseen
traces after selection. Score the hive proposal separately.

## Outcome

The local Qwen3-1.7B Q8 hive proposed dropping replace. That loses
truncate, clip, unique, trim, stretch and shift even after resynthesis.
Pandora's finite search found only one removable instruction, all.
The reduced programs for clip, stretch and shift use drop first seen.
The first row enters with no previous row, so the conjunction is false
on every iteration. Others retain their original executable tokens.

I held the 51 selectors, 18 stage plans, strengths and eight tasks
fixed. Candidate matching uses the original 100 synthesis examples
plus 24 inputs of length k+1, one per strength. Without a long trace,
a prefix can appear equivalent to all on clip and shift. Search takes
unions of the vocabulary masks for matching programs. An independent
enumeration over the same match table checked all 65,536 subsets.
Only the full set and the set without all support every task. Each
further single deletion loses at least one operation. This is a minimum
within the supplied grammar. It does not show that a different encoding
or interpreter needs 15 operations.

Independent execution checked 168 replay cases and 8,736 short traces.
The active adversary search receives the reduced programs for all three
metrics. The original source shelf is still checked before linking, and
its files are unchanged. A temporary shelf test rebuilt all eight sources
with the saved restriction using scripted proposals. It also checked
offline reuse, missing files, rejected proposals and corrupt metadata.
The full nested test uses a scripted hive. Only the instruction deletion
proposal above is attributed to the live model in this experiment.

The vocabulary shrank from 16 to 15. Token occurrences grew from 39
to 45 and the new filters maintain a set of seen pairs. No speed or
memory improvement is claimed. These are instructions for paired
trace processing. Their meanings, the references and search objective
are supplied code. This work does not change a creature's controller.

## Reproduce

From the repository root in PowerShell, use the local hive and a fresh
temporary copy of the eight source programs.

    @'
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from shutil import copyfile
    from library.methods import primitive, instructions
    from pandora.hive import consult
    with TemporaryDirectory() as folder:
        for path in primitive.SHELF.glob("*.json"):
            copyfile(path, Path(folder, path.name))
        primitive.SHELF = Path(folder)
        print(instructions.develop(consult)[0])
    '@ | python

Offline replay follows.

    python -m pandora methods --instructions
    python -m pandora methods --adversaries
    python -m unittest pandora.test_instruction_genome pandora.test_primitive_genome pandora.test_adversary_genome pandora.test_verification_genome pandora.test_method_genome pandora.test_methods pandora.test_compiler_genome pandora.test_research_toy pandora.test_toy pandora.test_hive pandora.test_pandora
    python -m pandora compiler
    python -m pandora toy volumes/leaky_funnel_probe.py --check

All 64 tests passed. Compiler replay and the 183-page site check passed.
