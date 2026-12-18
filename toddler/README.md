# Toddler asks what to try next

When two ideas explain everything you have seen, what would make them disagree?
Toddler proposes one experiment. You supply an independent observation.

~~~console
python -m toddler
python -m toddler --answer 3
python -m toddler --answer 0 --json
python -m toddler --answer 9
python -m unittest toddler.test_toddler
~~~

In the [Genesis pilot](https://github.com/trbremm/creepy-crawlers/blob/47dad715/log/2026-12-18/0148-genesis.md), start and direction
always changed together. The demonstration uses the moving mark's two familiar
outcomes. Toddler fits one lookup per field and varies one field at a time
using values seen in the examples. It asks for a turn from 0 anticlockwise.
An answer of 3 leaves the start rule. An answer of 0 leaves the direction
rule. An answer of 9 rules out both. These replies are alternatives to try,
not measurements. The two lookups can miss a physical rotation rule.

## Bring a problem

Save an object like this in a UTF-8 file and run
`python -m toddler my.json`. Use nonempty string labels, including for numbers.

~~~json
{
  "target": "the flower colour",
  "cases": [
    {"when": {"soil": "sand", "light": "sun"}, "answer": "red"},
    {"when": {"soil": "clay", "light": "shade"}, "answer": "blue"}
  ]
}
~~~

Only use inference when the factors can be recombined. To restrict available
experiments or compare other rules, supply predictions for every case.
All rows must have the same factors and candidates. Add an answer to a row
to record evidence. Leave it out for available experiments.

~~~json
{
  "target": "the mark's position",
  "cases": [
    {"when": {"turn": "none"}, "predictions": {"paint": "0", "beam": "0"}, "answer": "0"},
    {"when": {"turn": "quarter"}, "predictions": {"paint": "3", "beam": "0"}}
  ]
}
~~~

Toddler rules out candidates that disagree with any answer. Among equally
priced probes it minimizes the largest group that could survive a reply.
Ties follow case order, then field and value order alphabetically in inference
mode. It stops with one remaining candidate, no fit, or no available
disagreement. A lone survivor can still be wrong. Use small deterministic
problems with exact observations. Repeated noisy outcomes need a different model.

Repeat `--answer` in order to replay multiple replies. The tool writes no files.
In Python, `from toddler import ask, answer, demo`, then `p = demo()`,
`ask(p)` and `ask(answer(p, "3"))`. Save the returned problem from
`answer` as JSON to resume. Keep your evidence source separately.

This is a handwritten offline Council instrument. The question pattern,
single-factor model family and selection rule are supplied. It neither runs
experiments nor controls a creature. No language model runs here.

## Council replay

Run `python -m oppenheimer toddler` for the same local tool. To check the
historical comparison, run `python -m toddler.replay` with Git and the
Genesis commit 0153bc94 available locally. It compares proposed questions
with recorded long arcs. A tie is a missing prediction, never an answer.
