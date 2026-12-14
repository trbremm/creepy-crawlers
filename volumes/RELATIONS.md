# Nuclear relations · first shelf

[Play with the crossing](../docs/volume/relations.html) · [Compiler](relations.py) · [Trials](test_relations.py) · [Notebook](../log/2026-12-14/0226-what-survives-folding-a-relation-into-a-part.md)

Take two straight wires and two crossings. Both return whatever enters. Force the middle low. The straight pair now gives 0 and the crossed pair gives 1. Flip the middle instead and the difference disappears. **A useful part boundary depends on what somebody can do next.**

## Run it

Open the toy directly, edit the joins and save the tree. From the repository root, for a saved file in the current directory and fresh output names, run

~~~powershell
python -m volumes.relations relation.json path.json
python -m volumes verify path.json
'{"bit":true}' | python -m volumes run path.json
python -m volumes.relations relation.json short.json --fold
python -m unittest volumes.test_relations
python -m volumes.check_relation_volume
python -m volumes.check_relations_page
~~~

The compiler uses the standard library. The radial replay uses the existing NumPy, PyTorch and hive checkpoints. The optional page check uses Playwright and Chrome. No actuator connection. These are designed exact operations and fixed-input replays.

## Language and reader contract

A tree is a JSON string I, X, Z or H in quotes, or a two-element array of trees in travel order. Nest up to 32 joins deep. Each node describes the allowed pairs (input, output). Exactly one destination per input. For example [["X","X"],"Z"] has two children. Its left child is itself a relation and can be copied into another tree. In the interaction diagram convention, follow the leg through each vertex, keeping the inside of a folded vertex available in the source. The cut in the toy inserts a unary operation after the selected leaf. Doubling copies the underlying letters and resets the probe.

~~~python
from volumes.relations import table, plan, graft, indexed
from volumes.artifacts import build
pair = ["X","X"]
assert table(pair) == (0,1)
assert plan(pair) == {"word": ""}
assert plan("H","X") == {"missing_one_of":["Z","H"]}
twins = [pair, pair]
assert table(graft(twins,"RL","Z")) == (1,1)
xor = build(indexed("I","X"))
~~~

The robot integration was tested in the shared lab checkout. This branch's base lacks the separate robot registry and Frankenbolt fixture. The inheritance test skips when the registry is absent. Once the robot shelf is available, run `git apply volumes/relation_robot.patch` if the relation gene is missing. The same tree fits a robot genome gene. Insert this gene, wire the stroke's reverse input to seam.answer and replay the existing actuator checks. The [inheritance test](test_relations.py) does this on Frankenbolt.

~~~json
{"id":"seam","part":"relation","inputs":{"bit":"heading.reverse"},"params":{"tree":["X","X"]}}
~~~

Keep the genome. Grafts address L or R at each fork and copy by occurrence. The runtime schedule is flat. It does not expose a mutation API. To change a descendant, graft in the source and recompile. The emitted program and its checks cannot reconstruct the source tree. This uses the scalar genome builder and robot registry. Bud development, pulse grammar and field-diagram syntax remain separate.

## Datasheets

**Common contract.** Source and destination each carry a labelled bit in the same frame at the same tick. Arity two as a graph, one input as a function. Directed, deterministic, total, no clock or state. Source supplies its bit, join knows its ordered destinations, receiver knows which rail means what. Composition connects the output to the next input. Read destination i of A, then that destination of B. This is ordinary relational composition restricted to functions. Association changes grouping only. Each table lookup costs one addressed read. The unfolded scalar backend spends one select and one nonzero per leaf. No new learned weights. The browser animates travel for readability.

| Relation | Destinations for 0,1 | What survives | Dual, repetition and failure | Source and evidence |
|---|---|---|---|---|
| I, wire | 01 | Both distinctions, unchanged labels | Neutral, own inverse. A reversed receiver misreads it | Free direct link when folded. Both inputs checked |
| X, cross | 10 | Distinction, reversed sign | Own inverse. Two cancel at the boundary. A cut can expose both | Swap rails or add one modulo two. All 16 pairs and 64 triples |
| Z, erase low | 00 | Known destination only | Idempotent, no inverse. Side exchange gives H. A later request for the start fails | Both routes end low. Erasing after a flip hides the flip |
| H, erase high | 11 | Known destination only | Idempotent, no inverse. Side exchange gives Z | Derived as Z then X. Also a direct literal table |
| Addressed choice, extra capability | a,b → a,b,selected result | Both originals plus a derived answer | Fixed b hides one branch. Swapping the branches and complementing b cancel | [indexed](relations.py) uses two unary child modules and four extra scalar ops before wiring copies. Three frozen selector calls for the radial answer |

The choice join takes two relation operands. Each child sees a alone. The selector sees b and both branch answers. Original inputs reach their own output ports by fan-out. The extra output can be recomputed from them, so it increases immediate access without increasing joint information. This preserves the two input readouts, with no evidence about loading, competition for physical resources or two arbitrary stateful organisms.

**Four jobs for the same table.** As a description, X records pairs 01 and 10. As a constraint it rejects 00 and 11. As a computation it routes one input to the other side. As an available option it lets an address change what a board can express. The compiler runs the forward function. It has no general constraint solver. A geometric crossing needs isolated tracks and interpreted endpoints. An intersection alone supplies neither merging nor a choice.

## How small is small?

Breadth-first search in [closure](relations.py) visits at most four tables and tries each allowed letter from each. It minimizes letter count with free wire. A flip alone cannot erase. Z alone cannot invert. No single map generates all four by chaining. **X and Z suffice and are minimal for this grammar.** H is convenient shorthand. The optional fold emits the shortest X,Z word, so a literal H may take more steps under that cost model. Comparing complete tables decides all possible ordinary continuations here. It cannot certify edits or stateful delays. A missing-one-of report lists single-letter extensions from this alphabet, never a unique physical cause.

For a new goal write answers in order 00, 01, 10, 11 for inputs a,b. Take entries 0 and 2 as the low table, 1 and 3 as the high table. Unequal columns witness that a chain reading a alone lacks access to b. Giving b control of that choice realizes all 16 tables. For example I,X yields XOR, Z,I yields AND, I,H yields OR. X,Z yields NAND. Repeat the split on the next variable for any finite Boolean table. That construction may double branches per variable. It presupposes selection, constants, input access and wiring. It says nothing about acquiring the table.

## What ran

| Probe | Result | What supplied it |
|---|---|---|
| Unordered distinct two-link paths with equal endpoints | 32 of 120 pairs. One identical downstream table never separated them. Inserting I, X, Z or H split 0, 16, 12 or 12 respectively | Both possible inputs and all four suffixes. Counts overlap |
| Binary addition | 512/512 carry-outs for two four-bit words and incoming carry. 8/8 one-column sum bits | Each column supplies Z, I or H for local bit sums 0, 1 or 2, starting at the low end. Each set addend bit supplies X for parity |
| Movement | 512/512 signed heading updates. The inherited XX passed the existing 17-tick robot case. Forcing a high direction flag at startup changed +18/25 to −18/25 m/s | Four instructions on a line and both headings. A separate offline robot intent port, no live feedback |
| Formal language | 512/512 final truth values from four nested operations on both truth assignments | Keep, negate, conjoin false, disjoin true. Scope and truth supplied, no parser or reference resolution |
| Representation | 512/512 consistent side swaps. All 64 triples regrouped. Browser matched 64 edited paths on both input bits | Swap labels on both ends and interchange Z,H. Two widths and downloaded trees exercised |
| Third output | 16 distinct functions. 4 with the selector pinned. Both inputs retained in the compiled path | All 16 branch pairs × four rows per condition. Frozen [radial hive selector](check_relation_volume.py) seeds 11, 29, 47 each matched 64/64 answers with four pinned tables at deployment geometry |

Each length-four path was compiled once for the domain checks. The same rail tables served all three interpretations. These checks share encodings. They cannot establish three independently acquired concepts. The neural check reuses the [existing trained selector](../agent_shelf/information/branch.py) and its sign readout. The test harness supplies destinations and sends bits between calls. It does not learn a genome or run an LLM.

## Recursion and the cost of forgetting

Two destinations describe an entire subtree. Evaluating a parent uses the same law at every height. A balanced source keeps O(n) occurrences and O(log n) levels, while one boundary costs two bits. The scalar execution still follows a serial chain. Among uniformly enumerated chains of lengths 1, 2, 4 and 8, exactly 2/4, 4/16, 16/256 and 256/65536 transmit the initial distinction. Any erase destroys it, so the surviving fraction is 2⁻ⁿ. For a known chain and fair input this is also the average input information in bits. Hiding the chain changes the observer's question. A secret fair choice of I or X alone makes the output independent of the input.

A known clamp site needs only the downstream table. Replacement generally needs prefix and suffix. A constant suffix can make even that prefix irrelevant. For edits anywhere, keep addresses and children. We actually lost this distinction when a deep copy preserved a shared child reference. A right-hand edit changed both twins. The repaired RLL edit in a doubled XIXI changes the root from 01 to 11 and keeps the left subtree untouched. This is a recursively preserved rule with a counterexample to automatic preservation of influence. Intelligence remains an open question.

## Construction map

Read each row as a proposed minimum context and the smallest way to break the analogy. Only the finite operations above enter the working shelf. Other rows are research questions.

| Family | Available construction or missing local resource | Distinction to challenge next |
|---|---|---|
| Identity and distinction | I preserves a label. XOR compares two labelled inputs | Hide the second address and vary it |
| Equivalence and opposition | Equal tables define equivalence for endpoint continuations. X exchanges two sides | Clamp inside XX and II |
| Similarity and difference | XOR is one-bit Hamming distance. Multiple features require alignment and aggregation | Swap two unequal features on one side only |
| Order and precedence | Directed sequencing. XZ and ZX differ | IX and XI coincide. Ask for the earlier value |
| Adjacency and distance | A wire declares incidence. A hop count needs retained edges and a unit | Subdivide I. Count hops after folding |
| Containment and membership | A tree contains occurrences. A set needs a membership predicate and universe | Duplicate the same child. Ask which occurrence changed |
| Orientation and symmetry | Swap both labels and conjugate the maps. X remains X | Leave one frame fixed |
| Reference and address | b selects a table. L/R selects a child | Hold tables fixed and flip b, then change just the selected table |
| Dependency and causality | Change an input while holding the other fixed. A suffix can block influence | Compare a common driver with an actual intervention in a live loop |
| Permission and inhibition | Z,I implements a gate. Complement the control for inhibition | Release the gate. A dropped value needs storage to return |
| Correspondence and transformation | All total bit maps. Only I and X are bijections | Request a preimage of a constant |
| Synchronization and phase | X can label a half-cycle on a two-phase clock. A shared time reference is extra | Shift a read by one tick or introduce drift |
| Persistence and change | Compare two supplied samples by XOR. Persistence across ticks requires delay | Reset and read the first sample |
| Composition and decomposition | Join and graft are available. Factorization is ambiguous | Recover a particular child of I from its boundary |
| Reciprocity and asymmetry | I and X have symmetric graphs. Z contains 10 without 01 | Reverse a wire. Z becomes partial and multivalued |
| Competition and cooperation | Selection arbitrates with a supplied winner. AND requires both participants | Remove the winner signal or deplete a shared resource |
| Conservation and exchange | A permutation conserves distinguishable rails and exchanges occupancy labels | Merge both destinations. Energy and material require separate accounts |
| Part and whole | Reuse the whole as a child and retain the source | Edit one of two inherited copies |
| Observer and observed | A reader restricts the allowed ports and interventions | Grant a midpoint clamp or hide the orientation key |

## Where to look next

- **Mathematics and topology.** These are endomorphisms of a two-element set. The associative law comes from substitution. With the discrete topology every preimage is open, so continuity cannot pick a generator here. Incidence, oriented attachment and access to a cut do matter. Compare [time gluing](time_gluing.py) on a torus, where changing the seam can change which paths close. Extending to graded fields would need a metric and error bound.
- **Physics.** A half-period offset can turn reinforcement into cancellation under superposition ([OpenStax](https://openstax.org/books/physics/pages/17-1-understanding-diffraction-and-interference)). Two Xs cancel by permutation alone. The [moiré intersection](moire_intersection.py) and [time-face experiment](../log/2026-12-13/1222-walking-around-the-time-face-of-a-hypervolume.md) suggest moving the observer while preserving the pattern. A moving fringe, summed wave and crossed track have different update laws.
- **Information and criticality.** Ask which intervention survives, as in the [transformer two-bit channel](../transformer_shelf/README.md) and [hive reader](../agent_shelf/information/README.md). Conditioning on the address matters ([MIT information measures](https://ocw.mit.edu/courses/6-441-information-theory-spring-2016/pages/lecture-notes/)). The fall in transmission is combinatorial. It supplies no critical point. The local feedback checks concern dynamics.
- **Language and cognition.** A continuation can distinguish histories ([Stanford notes](https://web.stanford.edu/class/archive/cs/cs103/cs103.1254/guide_to_myhill_nerode)). Editing the interior expands the experiment. Try clearing hunger after an exception versus a cancellation in the [language shelf](https://github.com/trbremm/creepy-crawlers/blob/e085b9ef9facbab99013f9a2e0254fdfe9eb3647/language_shelf/README.md). [Compositional semantics](https://plato.stanford.edu/entries/compositionality/) motivates keeping scope. [Gentner's analogy proposal](https://groups.psych.northwestern.edu/gentner/papers/Gentner83.2b.pdf) suggests testing transfer of relational organization while changing objects. Here we supplied the correspondence.
- **Development.** Borrow the strategy of assaying variants in a common background from [developmental enhancer comparisons](https://pmc.ncbi.nlm.nih.gov/articles/PMC13131660/). In the [genome lab](GENOME_LANGUAGE.md), copy a working child, keep its neighbors fixed and mutate one addressed join. Selection could favor paths preserving a late cue. Neither biological irreducibility nor spontaneous emergence follows from our constructed genes.
- **Compiler and hive.** The [interaction diagrams](https://github.com/trbremm/creepy-crawlers/blob/bcba308ad93855b6934582a49f2a496289abcfa5/volumes/diagrams.py) retain children when a vertex is reused. A hive worker could transmit a table for evaluation, a suffix for a specified clamp, or a tree for future grafts. Test two workers given equal-size messages and an edit announced later. This would test the self-assembling workflow beyond this hand-built handoff.

The next discriminating experiment is a delayed join. Put a one-tick delay initialized to 0 before X or after X. On a steady stream the two paths agree after startup. On reset the first expects 1 and the second 0. If the reader can reset the circuit, the table must grow a time boundary.
