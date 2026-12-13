# Which leaf keeps the most intentions open?

> Keep following the light unless something gets in the way.

Imagine the light goes behind a crate. The creature pauses. Now remove the crate while the light stays hidden. It still remembers where the light was. **Should it set off in that direction or wait for the light to return?**

The sentence leaves room for both answers. The moment the path clears tells us what distinction the creature might have to keep. A designer that encoded only "there is a target" could have thrown the distinction away before we knew to ask.

## An experiment you can change

Run in the repository root with Python 3.10 or later. No model or packages required.

~~~powershell
python -m agent_shelf.information.leaf_lab
python -m agent_shelf.information.leaf_lab --first M
python -m agent_shelf.information.leaf_lab --goals pause both
python -m agent_shelf.information.leaf_lab --event clear --goals all
python -m agent_shelf.information.leaf_lab --event clear --goals all --budget 1
~~~

Reproduce the full sweeps with python -m agent_shelf.information.breadth and python -m agent_shelf.information.leaf_geometry. Run python -m unittest agent_shelf.information.test_breadth to compare the saved results. The [prediction](../log/2026-12-13/1049-prediction-for-choosing-leaves-across-possible.md), [first results](../log/2026-12-13/1052-seven-reusable-leaves-emerge-when-the-language.md), [geometry comparison](../log/2026-12-13/1054-an-edit-changes-the-most-reusable-boolean-leaf.md) and [scoring controls](../log/2026-12-13/1056-restricting-which-questions-count-reverses-the.md) record the order of the investigation.

Change the event to now, flip, clear or set. Supply a custom goal as eight binary answers for worlds 000 through 111. The order is L (light visible), M (remembered bearing available), B (obstacle sensed). A 1 means continue pursuit. We assume pursuit has started. The bits supply neither a heading nor a motion plan.

The linguist pointed out that an exception releases an obligation. It leaves the response open. We crossed two possible meanings of pursuit with two assumptions about obstacles. The rows are **operational completions**, with no probabilities assigned to the owner.

| Goal | When pursuit continues | Answers | Distinct messages needed now / after one possible flip |
|---|---|---|---|
| see | L | 00001111 | 2 / 2 |
| remember | L or M | 00111111 | 2 / 4 |
| pause | L and no B | 00001010 | 2 / 4 |
| both | (L or M) and no B | 00101010 | 2 / 6 |

The first two rows assume a sensed obstacle is passable and detouring counts as following. If B means a genuine blockage, use the last two. If the owner means "stop permanently", we need a history signal. If only some obstacles are passable, we need a way to tell them apart. Adding more circuits over the same three flags cannot supply that distinction.

## Build across the readings before committing to one

A leaf is a loop-free Boolean formula with one bit of output. Each of two leaves can see all three inputs. Together they send at most four messages. The decoder sees the message, the requested goal and which signal will change, including the possibility of no change. It cannot consult the sensors again. The event is supplied by the experiment. No part has to predict it.

Two design decisions have different answers.

* **Install one leaf while the intention is open.** After clarification, choose its partner before sensing. Which first leaf offers the most possible completions?
* **Install both before clarification.** The message has already been sent when the owner clarifies. How many different readings remain answerable from that one code?

When a single flip is possible, **visibility is the only first leaf that can serve three of the four readings.** Keep L. Pair it with M for remembered pursuit, or B for pausing on obstacles. Either also supports following visible light. The fourth reading needs six distinct messages. No pair can serve it. If both leaves are fixed, the best coverage drops to two. LM and LB tie but preserve different questions. Giving remembered pursuit more weight than pausing favors LM and reversing those weights favors LB. Under the stricter blockage assumption L, B and their XOR tie as first leaves and only the simpler pause reading fits.

Visibility wins all six permutations of the sensor roles. Before any possible change, every first leaf ties because its partner can simply compute the requested answer. With both leaves fixed, the best snapshot code covers three readings. This is how the event changes what a designer should build.

### A failure in two worlds

Start in 100 and 110. Both have a visible target and clear path. The message (L or M, B) is 10 in both. Turn off L. The worlds become 000 and 010. The instruction that allows remembered pursuit now requires opposite answers. No decoder that received 10 in both can recover that contrast. [The raw sweep](information/breadth.json) also records the longer crate example, with B appearing, L going dark and B clearing.

A useful distinction from the project adviser is that answering a question can be easier than updating the retained state. The code (L, M and B) answers whether the light will be visible after any toggle. It maps 000 and 001 to the same message. Toggle M and the new second bit should differ. Check the update separately before putting such a code in a loop.

## How to manufacture candidate leaves

For each goal, give every world a row of answers, one column per possible event. Equal rows can share a message. The number of distinct rows is the minimum number of messages. In a graph whose vertices are worlds, connect two worlds when some required answer distinguishes them. A leaf separates vertices on opposite sides of its cut. A pair works if the union of its cuts covers every required edge.

There is a shortcut for the first leaf. **Count how many distinct answer rows lie on each side of its cut.** If either side contains three, a second bit cannot finish the job. Otherwise assign the two rows on each side different second-bit values. That constructs a partner. The [small search](information/leaf_lab.py) enumerates valid partners to find inexpensive formulas. The [larger search](information/leaf_geometry.py) uses the row criterion without building all pairs.

This also gives a use for a zeta transform during design. Order partitions from finer to coarser. Put a unit of weight at each goal's required partition. Sum the weights above each available message partition. This is the [incidence zeta](https://sporadic.stanford.edu/reference/algebras/sage/combinat/posets/incidence_algebras.html) of that order. It counts exactly the goals a fixed code can answer. For a first leaf, take the **union** of goals across possible partners first. Adding their scores would count the same reading repeatedly. The [tests](information/test_breadth.py) compare the transform with constructing actual decoder tables for all 8,001 pairs at three horizons.

The earlier [loop and shelf study](../log/2026-12-12/2137-zeta-functions-as-compiler-tools-results-loop.md) asked a different question. Here the unlabelled toggle graphs for LM, LB and MB have identical adjacency matrices. Every cycle count therefore agrees. All carry two bits of entropy and cost zero gates to encode. Yet they serve two, two and zero edited readings respectively. The incidence calculation succeeds because it includes the required distinctions. It matches direct counting. We found no extra predictive power from unlabelled loops and made no inference about the Riemann zeta function.

## Seven points and what survives a change of scale

Remove the language prior. Count every nonconstant Boolean goal once up to exchanging yes and no. Likewise identify leaves up to complement and ignore the order of the two wires. The first unexpected regularity was that all 8,001 different pairs produce only 2,667 partitions. Each has three bases. For example, any two of L, M and L XOR M retain the same information. Dropping either loses a distinction. **Indispensable factors need not be unique.** A loop-free XOR can itself be assembled from simpler input wires.

Only seven of those partitions support updating the whole code after every toggle. The seven nonzero parity questions are the points of a [Fano plane](https://mathworld.wolfram.com/FanoPlane.html). Each line lists three questions for which knowing any two gives the third. Write + for XOR.

~~~
L     M     L+M
L     B     L+B
M     B     M+B
L     M+B   L+M+B
M     L+B   L+M+B
B     L+M   L+M+B
L+M   L+B   M+B
~~~

A line supports seven nonconstant questions up to complement. Three are its points and four single out one of the four possible messages. Three lines go through each point. That gives 1 + 3 x 6 = 19 options for a first parity leaf. The whole plane covers 7 + 7 x 4 = 35 goals. These counts describe the questions the geometry supports. The points themselves are only the parity questions.

We [predicted the four-signal counts](../log/2026-12-13/1052-prediction-for-four-signals-and-the-geometry-of.md) before testing them. The 15 parity points form 35 lines with seven through each point. The direct answer-table search matched the generated **set** of 155 questions, including the 43 reachable through each parity point. It also checked the alternative that allowing one flip admits extra goals which fail on longer sequences. None did at either size.

| Events after sensing | Three signals, best first leaf | Four signals, best first leaf |
|---|---|---|
| One possible toggle | Any nonzero parity, 19 / 127 | Any nonzero parity, 43 / 32,767 |
| One possible forced zero | Any pairwise AND, 23 / 127 | Any pairwise AND, 59 / 32,767 |
| One possible forced one | Any pairwise OR, 23 / 127 | Any pairwise OR, 59 / 32,767 |

For the toggle result see the [general argument](LEAF_PROOF.md). For forced values these are finite measurements. The [enumerator](information/leaf_geometry.py) and [full counts](information/leaf-geometry.json) also cover repeated events.

## What overturned the ranking?

Suppose a decision can be supported by A and B together, or by C alone. Keep (A AND B, C). If C is lost, the joint evidence matters. If A or B is lost, C alone decides. A designer can reuse the conjunction without recovering its constituents. Toggling A instead would sometimes require knowing B separately.

The information theorist challenged the AND result. Some goals become automatic when a signal disappears. We tried three valuations on exactly recoverable goals.

| Scoring after a signal is forced low | Three signals | Four signals |
|---|---|---|
| Each feasible goal counts once | AND 23, wire 19 of 46 | AND 59, wire 43 of 265 |
| Require every edited answer to vary across worlds | Wire 6, AND 2 of 12 | Wire 14, AND 6 of 50 |
| Weight by mean answer entropy across single losses | AND 12.075, wire 11.912 of 29.169 | AND 33.001, wire 27.201 of 163.410 |

The entropy row sums mean binary entropies over recovered goals, with equal worlds and equal single losses, excluding identity from the weight. The denominator is the sum over all feasible goals. This measures answer variability. A constant answer such as "stop whenever sight fails" could be essential to an animal.

There is a cost reversal too. On three signals, restricting the two encoder formulas to one binary lookup gate total makes raw wires win at 19 goals under loss. The unconstrained AND result uses the freedom to choose a more complex partner. We charge binary functions as one gate, input wires and complements as free, and add tree costs without sharing. The decoder can use a separate two-input table for each goal and event. Its table costs are recorded for the fixed winners. Selection and event delivery are supplied. These are combinatorial costs, not neuron counts.

Repeated losses removed 3 of 46 feasible goals at three signals and 30 of 265 at four. AND retained its 23 and 59. Try "only 001". Worlds 110 and 111 give identical all-zero answers under any one clear. Clear the first and then second cue and they become 000 and 001. This is where the toggle proof stops applying.

## What to try with an animal

Before the [capability plan](../volumes/PLAN_ir.md) selects parts, give competing readings a shared set of encounters. Record which encounters require distinct responses and when those distinctions become necessary. Ask whether a proposed leaf keeps those options open under the events the animal actually experiences. Keep an unrepresentable reading visible as a missing capability.

A first trial could present a moving light, hide it behind an obstacle, and remove the obstacle without relighting. Compare stopping with steering toward the last bearing. The creature must acquire and retain that bearing for this to test memory. The Boolean M here was supplied. No animal learned a policy in this study, no owner intent was inferred and no optimum over real volumetric parts was measured.
