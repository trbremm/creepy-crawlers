## 2026-12-14 13:37 — Monkeys synthesizes Python from examples

SPAWN predictions monkeys-synthesis-001 and monkeys-random-001. The previous
workbench retrieved scripts and transferred edits. Could examples alone drive
new code, and could one result supply a useful operation for the next search?

Pandora's [search](../../pandora/synthesis.py) enumerates small typed expressions,
merging equal example vectors. The designer supplies the grammar, size cost,
list mapping and example format. Monkeys stores approved trees in brain.py.
The [dialog](../../monkeys/grow.py) runs the search on a worker thread and
hands standalone code to the editor. No source corpus, neural weights or remote inference.

Early misses on Python 3.13.5, Windows. Price exhausted 60,000 attempts.
Cutting string formatting from numeric searches still missed at 28,427.
Concatenation had overwritten addition under an identical pattern key.
Splitting the keys and guarding duplicates restored addition. Five palindrome
examples selected case-sensitive reversal. Adding Abba alone yielded the
shortcut `x[0] in x.title()`. Adding Cat, empty text, rADar and abca
finally selected a lowercase comparison. These are development cases.

`python -m unittest -v monkeys.test_synthesis monkeys.test_studio` passed
10/10 including the Qt dialog, fresh input, editor and child process.
Price, slug, positive square sum, absolute gap and palindrome took 12,654,
467, 516, 307 and 33,189 attempts. The emitted functions passed 15/15
additional cases. Swapping the outputs of identical inputs changed the
answer for 50 from 49 to 51. After reopening the database the remembered
price operation yielded `sum([v + (v + (v + 1)) for v in xs])` in 101
attempts. A fresh invoice returned 22. Without memory it failed at size
three and also at the default 60,000 attempts. See [replay steps](../../monkeys/README.md).

With the solver fixed, `python -m monkeys.study` sampled eight compositions
per seed (11, 29, 47). Only six example rows reached each cold search.
The [24 outputs](../../monkeys/study_results.json) all passed the remaining
163 integer pairs in the -6 through 6 grid. These are 22 distinct sampled
recipes and 21 distinct emitted expressions. Some recipes simplify to -x.
This tests combinations of available arithmetic operations. It gives no
accuracy estimate for arbitrary requests. Novelty here means constructing
a body without seeing the target source. No claim about uniqueness across
other codebases. Next try asking the solver for an input where two plausible
hypotheses disagree before committing to either.

