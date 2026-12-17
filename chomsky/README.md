# Chomsky's compiler school

**[Follow a hive request](FLOW.md).** Run `python -m chomsky.flow --bits 101` and flip the first bit to redirect the second question.

**[Try the language architect](ARCHITECT.md).** Compare two real exchange histories, inspect the inferred grammar or decode a shorter message. Start with `python -m pandora chomsky-architect --demo collision`.

Does moving a pair of parentheses change what the hive would do? Try this in the repository root with Python and Node 22.17 or later. These tools run locally without a language model. They never dispatch a message or invoke code from the input.

~~~powershell
python -m pandora chomsky "a | b & c" --compare "(a | b) & c"
python -m pandora chomsky "cajal.ready -> mendel.ready" --compare "!cajal.ready | mendel.ready"
python -m pandora chomsky "let x = cajal.ready in x -> mendel.ready" --env '{"cajal.ready":true,"mendel.ready":false}'
python -m pandora chomsky "a & )" --trace
~~~

The first comparison finds a counterexample. Set a true, b and c false. The left expression succeeds and the right fails. The second agrees under all four assignments. Change an operator or a binding and inspect the new result. Comparisons enumerate up to twelve free Boolean names. An explicit environment requires all free names to be bound.

## Inspect the machinery

1. The [scanner](language.py) separates identifiers, integers, punctuation and keywords. Dotted names are inert input keys.
2. [Mendel](../mendel/chomsky.py) validates a genome and grows a 5 by 5 by 7 spring lattice. A [live pupil](../volumes/chomsky.mjs) receives parser state and lookahead through two receptors. Plastic contacts drive 19 competing outputs through the far face. They select reject, shift, accept or one of 16 reductions.
3. A supplied stack holds middle-sheet displacements and tree fragments. A shift consumes a token. A reduction joins fragments under a production. The supplied transition graph gives the destination after the choice. The school teaches each local choice by a positive or negative verdict. The exam worker receives no action table.
4. The compiler checks the completed tree, resolves local names with lexical scope, checks Boolean and integer types and emits typed register instructions. The evaluator is pure. A comparison returns either a witness or the number of assignments checked.

Use `--trace` to see the concrete tree and decisions, `--formal` for the deterministic SLR reference, and `--analyze --trace` for grammar states, transitions and decisions. Without either driver flag the expression bench loads the saved pupil. `--seed` selects 11, 29 or 47.

Precedence from tight to loose is parentheses, unary `!`, non-chaining equality `==`, conjunction `&`, disjunction `|`, then right-associative implication `->`. A local expression has the form `let name = expression in expression`. Free identifiers default to Boolean unless an environment supplies their types. Syntax diagnostics use zero-based token indices and source offsets.

## Supply another grammar

~~~powershell
python -m pandora chomsky --grammar chomsky/messages.json --analyze
python -m pandora chomsky --grammar chomsky/messages.json "if not quiet then ask cajal about signal" --trace
python -m pandora chomsky --grammar chomsky/conflict.json --analyze
~~~

A [grammar file](messages.json) is a JSON list of productions. Each is a list beginning with a nonterminal followed by its body. The first head starts the grammar. A head alone represents the empty string. Symbols that never head a rule are terminals. Use space-separated terminals for a custom input. `$` and `@start` are reserved. Tree leaves are token indices. Internal lists start with a one-based production number.

The [formal analyzer](grammar.py) constructs nullable, FIRST and FOLLOW sets, LR(0) item sets and transitions. It reports competing actions with the lookahead and a viable prefix of grammar symbols. The [conflict example](conflict.json) permits either grouping of three signals separated by “or”. An SLR conflict in general does not prove ambiguity. Conflicts prevent training.

A custom parse teaches a fresh pupil in memory, then starts a separate exam process. It leaves the original school intact. The pupil supports 32 states, 16 token kinds including the end marker and 16 productions. Use `--formal` for larger grammars within the tool limits of 128 rules, 32 symbols per body and 1,024 states. The bench limits input to 128 tokens. Custom grammars return syntax only. Bindings, types and evaluation belong to the built-in language.

## Replay the research

~~~powershell
python -m pandora grow "Do it. Grow Chomsky through Pandora with his own genome, volumetric brain and school, just like Mendel and Cajal. (there's lots of formal language analysis that he can use as tools without needing llms)" --body Lab --test chomsky_school --out spawn/local/my-chomsky
python -m pandora verify chomsky/school
python -m unittest pandora.test_chomsky_school
~~~

[Genome](school/genome.json) · [Grammar](school/grammar.json) · [Scores](school/scores.json) · [Prediction and controls](../log/2026-12-17/1102-chomsky.md).

The school supplied all 450 local situations. The learned skill is choosing parser actions and assembling them into longer parses with a supplied stack. The grammar, tokenization, stack operations, type rules and evaluation are provided. No claim of natural language understanding, spontaneous grammar discovery or safe autonomous execution follows from this test.
