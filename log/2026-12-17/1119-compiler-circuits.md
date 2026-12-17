## 2026-12-17 11:19 — Can the trace circuits execute Chomsky expressions?

Prediction before running. Composability. Lookup "boolean compiler substrate"
found no direct adapter. Reuse the two branches' own language and circuit
tools and L18's small-grid principle. Expect every well-typed case in
the two-operator grid to agree on all assignments. Reversing implication
must expose an error. Keep integer equality distinct from Boolean sameness.
This tests offline tools only. No credit to a live parser or a learned compiler.

### Result

[Chomsky](https://github.com/trbremm/creepy-crawlers/blob/cb4ea024/chomsky/language.py)
supplies tokenization, reference SLR parsing, type checks and register
instructions. [Pandora's substrate](https://github.com/trbremm/creepy-crawlers/blob/cff65685/library/methods/substrate.py)
validates its pinned add, less and select genome. The [adapter](../../pandora/compiler_circuits.py)
keeps register storage and dispatch in Python. It maps conjunction,
disjunction and Boolean equality to every, any and same. Negation
compares with false. Implication computes disjunction of the negated
first operand and the second. Integer equality uses the numeric circuit.
Addition is in the shelf but unnecessary here.

All 286 evaluations agreed across 41 expressions. The grid covers
four binary operators in both positions, two parenthesizations and all
eight assignments. Nine extra expressions check precedence, associativity,
binding, shadowing, constants and integer equality. Swapping implication
operands changed 54 answers. [Truth tables](../../pandora/compiler_circuits.json)
use sorted names and false before true. No arbitrary source execution,
live pupil, full trace interpreter, malformed-input coverage or speed claim.

    git fetch origin codex/cajal-school-1217 codex/pandora-toy-pipeline
    python -I -B pandora/compiler_circuits.py

Both probes read pinned Git objects in temporary directories. The two
lines need no combined checkout. Main was a822c0ab. The results are
branch comparisons, not evidence that these capabilities ship together.
