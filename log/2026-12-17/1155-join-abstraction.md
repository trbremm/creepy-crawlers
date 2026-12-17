# How much meaning must cross a join?

Baseline 3492c404. Lookup found no exact shelf match. Reuse SCHOOLS.md
on homomorphisms, the index controls in SPECIALIST_COORDINATOR.md,
Chomsky's word scanner, the interpreter's actual join programs and the
numerical shelf. Test the join of already processed blocks, not whether
arbitrary upstream filters commute with a split.

Prediction. With the grammatical shape fixed, one distinction (is the
original included?) suffices for count and the first two error moments.
Order should disappear under this map. A last-error reader should force
a split when both blocks are nonempty and their final errors differ.
Hold the blocks fixed while changing the join, then fix the join and
change a value. Test empty blocks and continuations. Compare symbolic
classes with actual distinguishable classes on a finite trace panel.

## Outcome

For a block of integer pairs let e be observed minus expected.
The summary h = (row count, sum e, sum e²) maps concatenation to
componentwise addition. Each row makes the same contribution on
either side of the join. The empty summary is (0,0,0). Thus h is a
monoid homomorphism, and the two orders give identical h. At n > 0
bias is sum/n, RMSE is sqrt(squares/n), and population spread is
sqrt(n*squares - sum²)/n. These answers are undefined for n = 0.
The implementation returns None then. The integer summaries are exact.
The final divisions and square roots use floating point.

The richer map retains the last signed error and uses the right
block's last error if it has one. This combination is associative
but order now matters. In particular the keep-last continuation
separates [7,7,2] from [7,2,7] despite their equal (3,16,102).
Changing only B from (1,3) to (1,8) makes the second reply unnecessary.
The first reply alone cannot restore future distinctions. Keep the
word at the sender for follow-up questions on the same snapshot.

The supplied receiver applies the interpreter's actual buffer plans
to summaries of input and selected rows. It groups words that give
the same answer and asks the sender whether its word belongs to a
group. Questions are deterministic, with the selected-only case
first. In this experiment a zero-length response is unambiguous when
the receiver sees one group. An unavailable requested bit fails.
A richer reply has the shorter reply as a prefix.

I used the custom parser from codex/cajal-school-1217 at
d1f498567a2c42ccc9a159abae6777449eb14678. Three newly taught pupils
(seeds 11, 29, 47) each completed the previous exam. Their decoded
programs were deduplicated before the transfer panel. The paired
trace interpreter and abstract receiver agreed for 918 programs,
40 traces (length 0 to 3 over three pairs) and strengths 1, 2 and 4.
That is 110,160 cases. Direct enumeration gave the same result.
Moments required 107,406 binary replies. Adding the last error raised
this to 121,114, an extra bit in 13,708 cases. This counts answers
about the join only. The receiver already has the block summaries,
program shape and join definitions. No claim about overall compression,
live traffic, learned abstraction or optimal coding follows.

All 1,600 block pairs passed composition and refinement tests. The
three saved numerical recipes agreed on the 39 nonempty panel traces.
The scope is the join after filtering. Applying unique independently
to [A] and [A] emits two copies whereas unique on [A,A] emits one.
Consequently the same summary cannot be assumed to transport a
history-dependent operation across an arbitrary partition.

## Reproduce

From the checkout in PowerShell, point to a trusted specialist
checkout for the three-seed run. The first command works standalone.

    python -m library.methods.trace_flow
    $env:CHOMSKY_SCHOOL = (Resolve-Path ../cc-cajal16).Path
    python -m library.methods.trace_flow --school $env:CHOMSKY_SCHOOL
    python -m unittest pandora.test_trace_flow pandora.test_chomsky_trace pandora.test_substrate_genome pandora.test_interpreter_genome

All 18 targeted tests passed with the school enabled.
