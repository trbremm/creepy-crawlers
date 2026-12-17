# Compiler genomes

Each JSON file here extends the numeric Python translator with one tested
expression. These are compiler rules, separate from the creature parts
registry. A passing replay is finite evidence for a scalar translation.
No creature part receives a ready flag.

From the repository root, replay this shelf without calling the hive.

    python -m pandora compiler

For a research helper that does not itself describe a complete simulation,
grow and test missing operations without building a site page.

    python -m pandora compiler swarm/sim.py --entry wrap --grow
    python -m pandora compiler mendel/heading.py --entry separation

The second command uses the same modulo rule on a different file.
Ordinary live growth does this automatically when compiling Python.

    python -m pandora toy volumes/leaky_funnel_probe.py --entry lead_trace --grow --live

On a shelf hit the compiler checks the expression against the grammar
and replays its tests. On a miss the local hive chooses which family to
search first. Pandora tries the remaining families if necessary. Mendel
emits JavaScript only from compiler-owned tokens. The model never writes
Python or JavaScript. The source module is parsed and never imported.

## Reading a rule

- The symbol and arity identify a reference operation. The version pins
  the expression grammar. Integers in the tree name zero-based operands.
- The hive's first family and the family that actually matched are both
  recorded. The modulo example needed a sign repair. Python's remainder
  follows the divisor, while JavaScript's follows the dividend.
- The two counts cover search and held-out examples. The deterministic
  grids and random seed live in [the compiler](../../mendel/compiler.py).
  Node runs the emitted expression against a Python or NumPy reference.
  Every case must be finite and within 1e-12 times max(1, absolute expected
  value). A control returning only the first operand must fail. The
  research genome includes a digest of every compiler rule used.
- An invalid saved rule stops compilation. A new rule stays in memory
  until verification and compilation succeed. Live toy growth also checks
  the interaction before writing products. Use the independent compiler
  command above to keep a rule when the full toy still needs another port.

The supported references are listed in the compiler. These checks cover
finite real scalar inputs in the tested range. Array broadcasting, signed
zero, exceptions, extreme magnitudes, arbitrary Python and unfamiliar APIs
are outside this evidence. A failed search is reported and never promoted.
To extend the search, supply a trusted numeric reference and reusable
grammar operations. The hive cannot grant itself access to other functions.

[Experiment and negative controls](../../log/2026-12-17/0826-compiler-genome.md)
