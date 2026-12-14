# A question that can arrive later

[Play with the switch](../docs/basis/index.html) · [Evidence atlas](atlas.md) · [Predictions and handoff](../log/2026-12-14/0337-can-a-generated-gate-language-keep-a-question.md)

Write a zero and a one. Ask for the left value while writing. On the next tick, ask for the right value. A circuit that stored its first answer says zero. The circuit that stored both values says one. This is the shortest separating history found by the volume compiler's memory explorer. Both circuits used exactly the same selector.

This is an experimental front end to the existing compiler. All claims below are isolated finite tests. The [independent verdict](../debt/pool/2026-12-14-five-call-selector-trees-cover-256-ternary-bit.md) verifies the bounded coverage and cost result. No part has been marked ready.

## Run it

From the repository root with Python 3.13, use the same commands on Windows and Linux.

~~~sh
python -m basis basis/shelf.json
python -m basis basis/shelf.json basis/cell.json
python -m basis basis/shelf.json basis/cell.json basis/inputs.json
python -m basis.build
python -m basis.cost
python -m basis.check
python -m basis.permit
python -m basis.edits
python -m basis.limits
python -m basis.frontier
python -m basis.page
~~~

The first three print the language, scheduled volume graph and answers (1,1,0,0). Build regenerates the shelf, ancestry, search and browser tables. Cost and check regenerate the matched-cost and behavioral records. Permit uses a separate integer ledger. To add the original Cambrian comparator, run `python -m basis.permit ../creepy-cambrian` with that checkout at 313bfed3 and that commit in Git. Page uses Python Playwright and installed Chrome. The toy also opens directly from disk.

## What supplies the language?

A shelf maps a name to 2, 4 or 8 output bits in binary input order, last port fastest. In [language.py](language.py) the generator infers arity, names and valid calls. All ports are bits by declaration. A genome pairs an ordered input list with a tree. Leaves are input names, 0, 1 or `old`. The latter reads the preceding output, initially zero. A call is a JSON array starting with a gate name. Try replacing the tree in [cell.json](cell.json) with `["pick","q",["xor","a","b"],"old"]`. The toy accepts the tree alone. Expand temporary folded gates before copying it. Its four-input tables stay in the tab.

[Network construction](language.py) adds named outputs in order. A bare name reads an earlier result this tick. A tilde before a cell name reads its previous result, including across cells. This reuses the delayed edge in volumes.genome. A shared clock, initialization, free leaf fanout, lexical substitution, indexing and the order of cells come from the host. A programmer supplies the developmental loop and its width. No time, resource, object identity or unbounded recursion type is inferred. A repeated wire preserves identity only as long as its binding survives.

The independent tree evaluator indexes a table. The other path recursively splits each table by argument, uses scalar nonzero and select, and adds zero to name an output for delayed edges. The existing volumes.engine checks the board, prunes it, schedules and runs exact scalars. Thus the backend already has a selector. The search uses only declared gates, constants and argument wiring, never backend instructions. Counts below distinguish tree calls, lowered operations and operand slots. None are physical wire lengths or timings. No training. The compiler receives complete truth tables from an external evaluator. This is expensive supervision, exponential in input width.

## What fits in five calls?

[Search results](search.json) include genomes, first discovery ordinal, steps, operands and the first differing row of a closest retained candidate on misses. All eight inputs of every retained representative were replayed on the compiled board. Search enumerates ordered child combinations by increasing tree cost, retaining one cheapest tree per eight-bit truth vector. In a pure tree, substituting a cheaper equal vector at a child preserves every parent row. This establishes bounded minima for this cost only. Neither internal edits nor sharing are preserved. Search stops at full coverage or depth in **calls** five. A dash means more than five.

| Supplied tables | Functions / 256 | Candidates tried | Route | Reset | Sum | Carry | Grant |
|---|---:|---:|---:|---:|---:|---:|---:|
| NAND | 133 | 1,389 | 4 | 5 | – | – | – |
| Selector | 256 | 135,548 | 1 | 2 | 4 | 2 | 2 |
| AND and XOR | 229 | 6,584 | 3 | 5 | 2 | 4 | 4 |
| Observed route and latch | 256 | 322,000 | 1 | 1 | 4 | 2 | 2 |
| All four generated shelf gates | 256 | 273,152 | 1 | 2 | 2 | 2 | 2 |
| Drop NAND | 256 | 210,970 | 1 | 2 | 2 | 2 | 2 |
| Drop XOR | 256 | 187,935 | 1 | 2 | 4 | 2 | 2 |
| Drop AND | 256 | 258,922 | 1 | 2 | 2 | 2 | 2 |
| Drop selector | 256 | 20,601 | 3 | 5 | 2 | 4 | 4 |

Grant here means request with neither veto set. The observed pair includes two targets by construction. NAND has four table bits, selector eight. For these five tasks removing AND preserves their optimum sizes and saves 14,230 candidate visits. For coverage alone the three binary gates are attractive. Selector alone is the smallest single-table solution tested for full coverage in this budget. Beyond the bound, NAND constructs negation by repeating an argument and AND by negating NAND. De Morgan then permits a sum of minterms for any finite Boolean function. This says nothing about unbounded storage.

### What did the constants do?

[Removing the literals](limits.json) reveals an exact boundary. With no constants a selector tree must return zero on 000 and one on 111. Each selector passes through one child, so induction gives both constraints at every depth. That leaves at most 64 functions. Five calls realize all 64. Supply either constant and one constraint remains, giving 128 attainable functions. Supply both and all 256 appear within **four** calls. Each constant doubles coverage here.

We also tried every single unary and binary table with both constants. Four asymmetric tables tied at 150 within five calls (0010, 0100, 1011, 1101). They beat NAND's 133. Thus three inputs are necessary for a single gate type to cover the cube in this budget. The selector is one sufficient ternary gate. This does not establish uniqueness.

### Can one arithmetic part build its own selector?

Yes. Try **Digit** in the toy. Add A and B. Q chooses which digit of the two-bit result to expose. The low digit is XOR. The high digit is AND. The original shelf expresses this as `pick(q,both(a,b),xor(a,b))`. We compiled it, captured its table 00101001, then gave search only that table and the two free constants.

**Relay** in the toy is the resulting switch. `digit(q,b,digit(q,a,b))` equals `pick(q,a,b)` on all eight inputs. Split on b. When b is zero the inner call gives q XOR a, and the outer returns q only when that value is zero. When b is one the inner call gives q AND a, and the outer returns either the complement of q or q. The result always takes a when q is one and b otherwise.

[The full sweep](frontier.py) tried each of the 256 possible three-input gates as the sole gate. No gate covered more than 200 functions in two calls. Twelve covered all 256 in three. Replaying all 3,072 winning trees gave 24,576 correct row outputs. Up to port permutation and Boolean duality (invert all inputs and the output), these twelve form two families of six. Representatives 00101001 and 10011010 reached 141 and 200 functions at cost two. The first reached all 256 after 16,940 candidate visits and the second after 31,085, counting the complete third layer. See [winning tables and example genomes](frontier.json). Three calls is optimal for worst-case coverage in this single-table model with at most three inputs. This later exploratory sweep is separate from the independently verified initial experiment.

The [extended shelf](extended.json) works with the same CLI. The toy loads both generations. The earlier comparisons and blind builds use the frozen four-gate shelf.

## A shortcut with two prices

[Ancestry](ancestry.json) records each search and promotion after compiled truth-table agreement. NAND supplied XOR and AND. The next search found `c XOR (a AND (b XOR c))` as a selector. Only the disagreement between payloads needs routing. Setting b=c hides every control change. With opposite payloads every control change is visible. A direct NAND search found four calls. Substitution of the promoted definitions duplicates children and costs 19 NANDs, or 77 lowered steps versus 17. Keeping the selector as one frozen table costs nine lowered steps.

[Equal budget](cost.json) exposes a search mistake. Keep the first shortest mixed tree for each function and only 25 fit five expanded NANDs. Reconsider the direct alternatives and 133 fit. This is exact because every expansion is a NAND tree and the mixed shelf retains NAND. The 108 recovered functions depend on tie order and the specific macro definitions. Store alternatives when the consumer can change its cost model.

[Blind builds and traces](replay.json) preserve four fresh same-model responses. Each saw the port names, table strings, acceptance domain, call budget and desired behavior, no tools or reference. One response per arm, no feedback, no invalid submissions. Machine search above is a separate comparison. Elapsed builder time and internal reasoning were not measured.

| Task and inheritance | Calls | Lowered steps | NAND expansion |
|---|---:|---:|---:|
| Three-bit odd parity, NAND only | 20 | 81 | 20 |
| Same with XOR | 2 | 11 | 15 |
| Hold disagreement unless enabled, binary shelf | 5 | 22 | 9 |
| Same with inherited selector | 2 | 14 | 39 |

Parity passed 8/8 rows per arm under a 30-call ceiling. Memory passed 4,096/4,096 four-tick histories per arm under a 12-call ceiling, including the expanded versions. The last two expanded boards take 37 and 157 steps. These examples show a cost reversal. One sample per arm cannot measure builder skill or establish an average benefit.

## Which boundaries survive?

* **Future questions.** The observer sees only the answer bit. Exhaustive reachable-state refinement over 16 events gives two classes for early selection and four for late. See [check.py](check.py). The late circuit matched 64 ticks of language_shelf.clause on two IDs and both voices. The test harness supplies voice reversal. Parsing, learned tags, hunger and third IDs remain outside. Equivalence of the two circuits for arbitrary later questions is falsified.
* **Timing.** The two-switch latch matched the engine latch on all 1,024 five-tick set/reset histories, including collisions. Lines of depth 1, 2 and 4 flush after the opposite writes and enough idle ticks. Feedback keeps the difference. The test indexes the delayed input directly. It does not exclude deeper lines on a short trace.
* **Development.** The reserved counter uses one repeated neighbor rule. A pulse toggles a bit and travels on if the new value is zero. At widths 1, 2, 4 and 8 the board matched modular counting for 4, 8, 32 and 512 alternating idle/pulse ticks. The eight-bit description costs 407 compact JSON bytes versus 12 for the recipe plus the shared Python expander. Its 120 operations execute within one tick. Physical carry latency is untested.
* **Held-out family.** After fixing the tables, search reconstructed all six transformer_shelf.channel.answers outputs on eight worlds, 48/48 bits. Three wires and three XORs suffice. The original task supplies all three registers here. This does not reconstruct a learned transformer, graft, compressed channel or reread policy.
* **A relation as data.** Three selectors interpreted every binary truth table supplied on four wires, 64/64 settings. A separate generated equality circuit agreed with the real compiler on four source/destination type pairs (scalar or flag). The harness validates the two-tag universe and builds the test boards. This is partial interpretation and one validation predicate. No self-hosting or autonomous optimization.
* **Organization.** A one-actor permit exposes occupancy. Claim reserves, cancellation presents a previously issued receipt. [The counterexamples](permits.json) use 0 for claim and positive integers for cancellation. At zero generation bits the first wrong release occurs at event 4, with one bit at 6, with two at 10. Breadth-first replay checked 13, 82 and 8,838 prefixes respectively through the first mismatch, including the original board. Claim, cancel 1, claim, cancel 1 is the smallest. A live occupancy bit cannot identify which tenure it represents. A fixed finite tag must eventually repeat under indefinitely replayable receipts. A bounded lifetime or external ledger changes the problem. No multi-actor claim here.

## A new consumer changes the answer

After main acquired the prompt retention census, [edits.py](edits.py) compiled all sixteen two-bit decoders and ran each on all four messages. Of the 256 encoders, 84 allowed a decoder of disagreement and 24 also allowed the question after resetting the first bit. This reproduces the independent contract count. [Decoder genomes and choices](edits.json) use a null second choice when reset cannot be recovered. The encoder and the decision about which question to ask remain external.

Sharing the two sources of c in the selector preserves all eight ordinary replies. Clamp the outer source to zero. A shared buffer loses both copies and a duplicated buffer retains the inner one. They disagree on 101 and 111. In this experiment a source is a named cell, so cutting just the outer edge is a different intervention. That control reproduced the duplicated buffer on all eight inputs.

**Next test.** Can a compiler retain the cheapest representation for each allowed cut without enumerating every possible internal edit? Start with source cuts versus edge cuts and use these two rows as regression cases.
