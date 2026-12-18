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

## When the best first question costs too much

There are two hidden switches. For two credits you can check whether they
differ. That leaves two possibilities and no money. Toddler can instead
inspect the left switch for one credit, then the right for one more.
Try a [four-candidate problem](switches.json).

~~~console
python -m oppenheimer toddler toddler/switches.json
python -m toddler toddler/switches.json --budget 1 --answer 1
python -m toddler toddler/switches.json --answer 1 --answer 0
~~~

The first answer narrows the possibilities to 10 and 11. The second
identifies 10. An unexpected observation such as 9 rejects every explanation.

For inferred questions, pass an explicit list of interventions your apparatus
permits. Run this from the repository root in Python.

~~~python
from toddler import ask, demo
p = demo()
p["available"] = [{"when": {"start": "3", "direction": "clockwise"}, "cost": 2}]
print(ask(p)["question"])
print(ask(dict(p, budget=1))["status"])      # unaffordable
print(ask(dict(p, available=[]))["status"])  # indistinguishable
~~~

Only listed, unobserved combinations are considered. They need a known
value for each fitted rule. For explicit predictions, omit impossible rows
and give each unanswered row its own optional `cost`.

Setting `budget`, `--budget` or a probe cost enables exact planning on
up to ten remaining candidates and 32 available questions. Each probe costs
a positive integer, default one. The initial budget is a nonnegative integer
or, if omitted, enough to ask everything. The planner minimizes the largest
number of hypotheses left after any consistent sequence of answers, then
the largest total cost. Ties follow row order. It may stop early if the
worst case cannot improve. The next question depends on the reply.
`answer` freezes the inferred forecasts, keeps the original observations
and carries forward only the unspent part of the promised worst-case cost.
The experimenter supplies feasibility, prices and answers.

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

Toddler rules out candidates that disagree with any answer. In legacy mode without costs or budget
it minimizes the largest group that could survive a reply.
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
historical comparison, run `python -m toddler.replay` with the bundled archives
from 0153bc94. Each file is checked by SHA-256 without requiring Git history. It compares proposed questions
with recorded long arcs. A tie is a missing prediction, never an answer.

## Turn both ways

Run `python -m toddler.replay` then `python -m toddler.paired_turns` with Node 22.13+.
Six compressed archives are checked by digest, so a shallow checkout works.
Toddler chooses the first reversal. Insight ranks anonymous prediction splits
before any night outcomes enter scoring. Check both opposite turns together.
A constant endpoint earns half the individual points and zero complete pairs.
See [the comparison](../log/2026-12-18/1000-paired-turns.md).
