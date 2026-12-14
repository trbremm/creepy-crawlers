# How much of the past can we erase?

Flip just the first sign. The last nine inputs are identical. These are the
last answers from one frozen relay, reset before each word.

| Ten inputs, magnitude 0.3125 | Final signal | Reader at ±0.3 |
|---|---:|---:|
| `----++-+--` | −0.2996530444 | quiet |
| `+---++-+--` | −0.3000233511 | negative |

The current input and eight previous inputs agree, so that window cannot
possibly answer both. A sliding window needs **nine previous signs** here.
Yet **five bits** suffice if the vertex updates a summary instead. There
are exactly 27 necessary states through ten ticks. The current input is
free in both comparisons.

Try it from the project root. The [saved diagrams](results/relay_binary.json)
run without the network. Change the signs or set the magnitude to 0.625.

~~~python
import json
from pathlib import Path
from volumes.history import load_table

runs = json.loads(Path("volumes/results/relay_binary.json").read_text())
amp = 0.3125
v = load_table(runs[str(amp)]["tables"]["signed"])
for text in ("----++-+--", "+---++-+--"):
    word = tuple(amp if c == "+" else -amp for c in text)
    print(text, v.run(word))
~~~

At 0.625 the whole table is a delay. Reset emits quiet. Thereafter emit the
previous sign and store the new one. Three states suffice, including reset.
This held across every one of the 1,024 ten-tick words and all shorter words
for that alphabet. The near-threshold example comes within 0.000024 of a
decision boundary. This measures exact decisions on this backend, with no
guarantee under noise, floating point changes or a shifted threshold.

## What was minimized

One relay_avg_s3 at density 1, portable CPU FieldRunner. Start each word
from reset. Read after **every** step. The signed reader emits −1 at or
below −0.3, +1 at or above 0.3 and zero otherwise. The question is whether
a causal deterministic replacement can give every required answer. It
gets the present input, a fixed reset state and the same transition rule
on every tick. No external clock, future inputs or access to the relay.
A word ending imposes no extra output. Longer runs remain unspecified.

* **Window length** is the smallest k for which the current symbol and
  last k previous symbols always determine the answer. Near reset the
  available prefix is kept intact. Missing samples differ from zeros.
  Group by these suffixes, increasing k until there is no conflict.
* **State count** is the fewest possible values of a recursively updated
  memory. Fixed-width storage costs ceil(log₂ count) bits, excluding the
  transition table. Prefixes can share a state even if past answers differed.
  What matters is what the consumer can still ask.

These are two different minima. An exact parity reader is a control.
Changing the oldest bit changes parity even after an arbitrarily long common
suffix. One running bit still suffices.

## Start with the original counterexample

[The predecessor sweep](substitution.py) gave three incorrect decisions in
49 pairs followed by zero. Go back one sample further. At equal age, compare
`(0, +.3125, −.3125, 0)` with `(−.25, +.3125, −.3125, 0)`. The fourth
signals were −0.299165 and −0.300149. The old pair and today's probe
cannot predict the answer. A difference in time since reset cannot explain
this comparison.

With all seven levels 0, ±0.25, ±0.3125, ±0.625, there are 2,800 nonempty
words through four ticks. Apply three readers to the very same signals.

| Reader | States through 1, 2, 3, 4 ticks | Prior slots through 4 | Bits through 4 |
|---|---|---:|---:|
| Signed | 1, 3, 4, 11 | 3 | 4 |
| Active, either sign | 1, 2, 4, 10 | 3 | 4 |
| Positive only | 1, 2, 3, 6 | 3 | 3 |

Even readers with the same output width need different amounts of memory.
The two four-state signed completions frozen after three ticks missed 91 and
77 of 2,401 fresh fourth answers. The new lower bound of 11 rules out **every**
four-state solution. [Tables and measurements](results/relay_history.json)

## Follow the same sign sequences further

Restrict the alphabet to two signs at one fixed magnitude per run.
Counts from the two alphabets cannot be combined into a mixed-amplitude model.

| Ticks from reset | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| States at 0.3125 | 1 | 3 | 3 | 4 | 7 | 14 | 17 | 22 | 22 | 27 |
| Prior slots at 0.3125 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| States at 0.625 | 1 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 |
| Prior slots at 0.625 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |

**A failed substitute need not mean too little memory.** At eight ticks two
minimal 22-state machines missed 12 and 8 of 512 fresh ninth answers.
Rebuilding over all nine ticks still needed only 22 states. The tenth tick
finally forced a larger machine. In the results, `previous_misses` scores the
two frozen machines on terminal decisions before rebuilding. These choices
illustrate ambiguity and do not bound the best or worst possible error.

The same-age test uses only words of one length. At four weak ticks it needs
one slot to predict that tick alone. The free clock would conceal a distinction.
For a single rule covering ticks one through four it takes three slots.

## Why the automatic search is exact on this domain

The [algorithm](history.py) uses a complete tree of observed answers through
horizon H. A prefix p has a **residual**, the answers to every possible future
word of length 1 through H−|p|. Only future answers enter this tree.
We compare trees by equality through the shorter available depth. This
resembles [finite cover automata](https://www.sciencedirect.com/science/article/pii/S0304397500002929).
Here outputs occur on every transition.

1. Visit prefixes shortest first, starting at reset. Keep a representative
   whenever its entire residual has no match among the retained trees truncated
   to its depth. Never merge by transitivity of partial agreement. A short
   observation can agree with two longer observations that contradict each other.
2. **Lower bound.** Each retained pair has a common continuation on which
   answers differ. Putting them in one deterministic state would require
   two outputs for that same continuation. The experiment checks each pair
   directly on the measurements, including all 351 pairs for 27 states.
3. **Construction.** Give each representative a state. On each symbol emit
   the measured answer and move to a representative extending the child's
   observed future. One exists by step 1. At a leaf any successor is legal.
   Induction on the remaining ticks proves every required answer. Choosing
   the first or last compatible representative produces the two tested tables.
   The machine starts in row zero and never consults the horizon.

The lower bound equals the size of the construction. This is a minimum
over all deterministic machines for these words. The upper bound stops at
H. The lower bound also constrains any longer exact solution containing the
same cases. A finite tree cannot certify an unrestricted recurrent network.
The original [finite calculus](CALCULUS.md) can prove all-time equivalence
when given a complete finite transition system.

## Replay or change the reader

~~~powershell
python -S -m volumes.relay_history
python -S -m volumes.relay_history --binary --depth 10
python -S -m unittest volumes.test_history
~~~

Add `--save my_run.json` to save a new set of results. Rows in `moves` follow
the listed input order and contain [next state, answer] pairs. To try a new
reader, supply a function of the raw signal. A stateful reader would need
its own state reset and replayed over every prefix.

~~~python
from volumes.relay_history import study, LEVELS
report = study(LEVELS, 4, {"loud": lambda y: int(abs(y) >= .5)})
~~~

The search enumerates all words, so cost grows exponentially. Its input
must be complete. Sparse recordings would require a different algorithm.
The [tests](test_history.py) independently enumerate small machines for all
64 binary response trees through two ticks, check parity and reset age,
and replay the exported relay tables. [Research record](../log/2026-12-14/0250-how-much-history-does-a-relay-reader-need.md)
