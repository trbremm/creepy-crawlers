# Which words must a shorter message keep?

A hive exchange can teach a rule by example. In the first two lines below, “field moss” selects X. The third line reverses the rule. What should the last line return?

~~~text
field moss X=7 Y=3 -> 7
field moss X=9 Y=3 -> 9
field moss X=6 Y=5 -> 5
field moss X=2 Y=9 ->
~~~

Chomsky's selected protocol returns **9**. The first example alone suggests 2. Try removing the third line, or compare the full history with a single example that already selects Y.

~~~powershell
python -m pandora chomsky-architect --file chomsky/examples/new.txt
python -m pandora chomsky-architect --file chomsky/examples/new.txt --compare chomsky/examples/old.txt
python -m pandora chomsky-architect --file chomsky/examples/new.txt --compare chomsky/examples/alias.txt
python -m pandora chomsky-architect --wire "field moss:Y?0:29"
~~~

The two comparisons enumerate all 81 argument pairs for the current keys. The first returns a counterexample. The second agrees throughout. This is equivalence of the requested function. Other bindings and historical explanations can still differ.

## What Chomsky inferred

The [formal tool](architect.py) aligns recorded examples with a final question. Names that vary become word slots. Numbers become digit slots. Constant labels and delimiters stay literal. Different observed run lengths license repetition. These assumptions constrain what the tool can discover. The [inferred grammar](architecture/grammar.json) permits an unanswered question alone or after any number of demonstrations.

Three newly grown parser pupils learned to assemble those records into trees. A separate input on the same volume learned to select among 16 proposals. Each keeps neither, one or both address words, prefers the earliest or latest distinguishing demonstration, and transmits either the original or the compiled bindings. The evaluator rewards correct answers, penalizes a wrong answer three times as much, permits abstention and charges for bytes. The candidates, scoring and decoder are supplied.

The first 120 training exchanges left two top proposals tied. One labelled reversal separated them. All three pupils then selected **both address words, latest distinguishing evidence and compiled bindings**. When X and Y are equal a demonstration gives no evidence about which one was selected. If there is no distinguishing evidence for the requested key, the decoder abstains.

## Where the proposal works

| Held-out records | Correct | Wrong | Abstained | Source bytes | Selected JSON bytes | Text bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Sibling | 127 | 0 | 0 | 20,907 | 5,969 | 2,159 |
| Transfer | 23 | 1 | 16 | 6,016 | 4,296 | 2,202 |

These are retrospective scores on archived exchanges, with repeated prompts. No model was called. Counts exclude a shared instruction header and the cost of distributing a codec. The later text format is a separate engineering improvement. It serializes the same program in 4,361 bytes instead of 26,923. It preserves current bindings, the query address and arguments. It discards the original prose, history and provenance.

In `field moss:Y?0:29`, the declaration selects Y. The question uses the first declaration (index zero) with X equal to 2 and Y equal to 9. More declarations go in sorted order separated by semicolons. A missing address stays explicit, as in `?field moss:29`. Use one digit from 1 through 9 for each argument and two alphabetic words per key.

~~~powershell
python -m pandora chomsky-architect --demo collision
python -m pandora chomsky-architect --demo reversal
python -m pandora chomsky-architect --demo missing
python -m pandora chomsky-architect --demo stale
~~~

The last case shows a limit. The record says night vep selects X, but the expected reply now uses Y. The archive reveals the discrepancy during scoring. The pupil cannot detect it from this body alone. No live hive protocol was changed.

## Reproduce

~~~powershell
python -m pandora grow "Do it" --body Lab --test chomsky_architect --out spawn/local/my-architect
python -m pandora verify chomsky/architecture
python -m pandora.chomsky_architect
python -m unittest pandora.test_chomsky_architect
~~~

[Lab notes](../log/2026-12-17/1115-chomsky-architect.md) · [Checkpoints and witnesses](architecture/scores.json) · [Wire sizes](wire.json) · [Compiler school](README.md)
