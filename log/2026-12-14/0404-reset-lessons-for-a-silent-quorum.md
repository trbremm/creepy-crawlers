## 2026-12-14 04:04 — Reset lessons for a silent quorum

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L36 Check leaks, equal inputs, resets and hidden readouts. Test [attachment before replacement]. **Do:** score instructions and vary [previous input][relay152]. [Try rewiring][relay153]. [Check transi
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

#165 after fe197bb5 and 68499afb. Reuse 695cb7e3 and parent 313bfed3, L36, #158 lesson prefixes and #160 cost comparison. Verify at the original cambrian tree 166d3cb3. Freeze before testing: 15 partitions of ABCD plus deliveries, quorum 3. Compare depth one, depth two, a first failing example from independent product search (all prefixes except final button), and blind ABCD (all prefixes). Hypothesis: the missing distinction is reaching one informative positive group, not surveying every pair. Expect guided success on ABCD with fewer than 491 distinct probes. Blind ABCD may tie it because monotone quorum tolerates any ordering, but duplicates can waste a prefix. One fit per arm after baseline. Price all unique probes including reset, answer reuse between fits, and charge product search separately. Transfer unchanged to quorum 4, using depth 3 as uniform comparison. Verify the best policy on compiled representatives and independent reference graphs. If blind also succeeds do not recommend a verifier as teacher. Report all mismatches. Stop at these 32 tasks and a counterexample to any unbounded claim.

PIVOT. One guided or blind trajectory failed every nontrivial distinct-source quorum. ABCD at quorum three learned six states, missed ACB and accepted ADD. Reopen only this failure. Prediction: retain multiple counterexample prefixes (#158), recover all within 16 fits using fewer distinct probes than uniform deepening. Rival: more cheaply use unordered subsets of size q-1 as initial histories. Predict exact since the environment is order-invariant. Compare this with all cyclic shifts of ABCD, which can miss noncontiguous pairs. Charge graph access to guided fits. Break unordered assumption with two noncommuting first letters. Stop at 16 fits, first repeated witness or proof.

BREAK. Retained examples passed all 32. Blind cyclic rotations did too. Sorted triples failed ABCD quorum four on ADBC. Sorted triple prefixes have AB, AC and BC but omit AD, BD and CD. Hypothesis: the missing access path is an intermediate pair, even though all large sets were supplied. Compare adding those pairs and one-at-a-time removals. Check whether a smaller blind set of permutations than four rotations passes both thresholds. Enumerate subsets of the 24 permutations in increasing cardinality through four, selecting on ABCD quorum four first, verify the first successful set on all tasks. Count failed search. Stop after first success or four. Reuse BAC ordered negative control.

GENERALIZE. ABCD and CDAB passed all 32, first fit 40 after 7867 probe calls. Any one of AD, BD, CD fixed sorted triples at 653 distinct queries each. Predict disjoint first pairs are sufficient across ordered permutation pairs. Rival: only distinct terminal triples matter. Sweep 24*23 ordered pairs, classify by prefix overlap and final letter on ABCD threshold four. Test the first example of every successful category on all 32 and try deleting the last event from both examples. No extension beyond the four-button world.

## CONSOLIDATE · What the learner actually needed

Two complete examples can both light the lamp and leave a broken receiver. Run
`python -m cambrian.curriculum ABCD ACDB` (ten states, misses ABDC),
then `python -m cambrian.curriculum ABC CDA` (16 states, 457 probes, 140 compiled
steps). Neither short lesson ever lights the lamp by itself. Each history
adds resettable prefixes to discover.learn. Scientist and table closure
supply further questions. Only a terminal bit comes back. No lesson or
verifier survives into Memory.compile. One delayed state and the current
button produce the updated bit in this tick. D is the implicit fourth input.

| Initial access or teacher | Exact tasks / 32 | Reset queries |
|---|---:|---:|
| depth one | 22 | 672 |
| one failing prefix | 24 | 1,441 |
| ABCD | 24 | 1,806 |
| sorted subsets | 31 | 3,692 |
| four rotations | 32 | 5,276 |
| keep failing prefixes | 32 | 2,623 |
| uniform depth q-1 | 32 | 14,207 |
| ABCD and CDAB | 32 | 3,430 |
| ABC and CDA | 32 | 2,946 |

Twenty-two tasks are always dark. All eight attainable distinct-source
tasks defeat one guided prefix. The other two count deliveries. The cost
unit is a distinct reset word within a task and policy, with caching across
guided refits. Counts exclude symbol length, compilation and verification.
Guided teaching needs the reference transition graph. Its product walks
visit 1,760 outgoing edges across fits, plus audit2's length-seven counts
and diagnostic controls. Blind rotations need no such access for training.
Use them for a one-off unknown mapping in this family. If the reference
is already available, directly tabulating its reachable states is simpler.

Of 552 ordered pairs of different permutations, **96/96** with disjoint
opening pairs worked and **0/456** with overlap did. Distinct last letters
alone failed 336 times. This classifies this learner on ABCD quorum four.
It does not prove a universal rule about unordered tasks. Sorted triples
plus AD succeed even with overlaps. On ordered BAC the unordered pair
curriculum cannot distinguish ABC and BAC, while depth two can.

Selection used ABCD quorum four. The other 31 tasks had already appeared
in earlier comparisons. They measure reuse, not fresh-world qualification.
Searching from scratch and replaying the full pair costs 7,867 + 3,430
queries with no cross-fit cache. Savings against rotations repay selection
on the fifth comparable panel. Exhaustively explaining the pattern cost
another 177,888 queries just for the pair sweep. The smaller curriculum
saves acquisition work. It doesn't make a 16-state answer cheaper to run.
The compiler implements the table. The choice of histories came from
handwritten enumeration and a reference check.

Reproduce with `python -m unittest cambrian.test_boards cambrian.test_discover cambrian.test_lessons`.
The five JSON records are named for their generating modules. The tests
regenerate them in memory. An additional check replays all 256 length-four
words on every short-pair board and compares each tick against the original
consumer (32,768 ticks). All-length evidence is the separate finite product.
This is isolated symbolic composition. No stochastic seeds or body.

## Handoff

Aim for less external help choosing what to sense. The curiosity board's
information reader suggested separating access cost from answer accuracy.
Its developmental question became whether prior examples could be removed
at runtime. L36 now fires on Cambrian learners too. Review used exact
consumer products rather than asking the chooser to grade its own output.

* #397 fe197bb5 includes the diagram and prompt lines (81ac4537, 2a2091f8)
  and #157/158/160. See 0315, 0326 and 0331 here. A reset fixes incompatible
  lessons. A single terminal bit can still hide different futures.
* #398 68499afb includes faec8006 and #162. See 0337. The question and
  body's needs determine which identities can be forgotten. L161 concerns
  eye geometry. The lamp selector remains handwritten.
* #400 b2d5f62c, 0351 and 0355, L54. Timing and parallax preserve a ray
  under different assumptions. #18 still needs a way to identify a source.
  Keep #20 separate. Do not treat prescribed motion as an active choice.
* #165 builds on #159/163 at 695cb7e3. Ten tests passed on the source
  Cambrian tree and thirteen including the new records on integration.
  Pool lead filed for independent review. No shelf promotion.

## RECUR · exploratory inheritance check

Reuse those same 32 fitted tables as hypotheses for Scientist. Predict that
tests through length four suffice to identify behavior in six or fewer
reset words per consumer, without identifying all source maps. Rival:
uniformly asking the distinct useful columns costs as little. Count
preparation and external questions separately. Challenge with ordered BAC.
Expect a silent mistaken inheritance because a column on which every
candidate agrees is never asked. Check the first shortest missing
distinction independently. Stop on this panel. If it fails, do not allow
the shortcut to certify unfamiliar consumers.

First result 66 versus 160 questions. But 22 of 32 cases were the same
dark behavior. ABCD separated it immediately. PIVOT to the #160 control.
Predict a fixed order with early stopping explains most savings. Compare
best fixed order over the 11 columns on this panel (subset dynamic
programming), with and without duplicates. Recompute the adaptive chooser
on just one copy per behavior too. Count words, not button presses.

CONSOLIDATE. Run `python -m cambrian.inherit`. The fitted tables supplied
10,912 local predictions (341 words each), collapsed to 11 useful columns
and 11 behaviors. Five fixed words suffice and four cannot do it in this
pool. Scientist selected an equivalent receiver in at most five probes
each, 66 total. Audit2 independently checked the selected tables over
every reachable state pair and verify replayed their compiled transitions.
These evaluator observations are excluded from acquisition cost. This is
closed-library identification, not learning a new task for 66 calls.
Twenty-two maps could never be told apart by this port.

The best fixed permutation stopping at behavioral agreement also needed
66 (ABCD, AABC, AABD, ACD, AAAA). Give one vote to each distinct behavior
and adaptive wins 39 to 40. Both fixed optima use hindsight and 2,048
subset evaluations each. This independently echoes #160. The reusable
operation is stopping at agreement on the output the consumer needs.
The risk is shared blindness. Ordered BAC answered no to ABCD, leaving
22 unanimous wrong models. The first failing word was BAC. The chooser
cannot discover a missing behavior by asking only where survivors differ.

DEFER broadening the library. Next compare a single independent check on
a permutation of a negative query against one more separating question,
using every ordered triple as an unseen trigger. Expect a single check to
miss most triggers. Drop the permutation idea if matched random probes tie.
No further training, downloads or external calls needed. No ongoing worker
for #165. Preserve #161 at 86fc206b with its active integrator (#399).
Separate #164 at 0b917f02 has a new page and frozen model records. Check
its reader against the original records and page before integrating.
Keep source records distinct from model reruns. This pass spent local CPU
and existing CI only. No new funded training budget or standing jobs.

Integration base 1467eff3 (#400 merged after five green checks). Research
revision 79c72dde on codex/quorum-questions. Rerun the thirteen tests above,
`node rationality/check_viewpoint.cjs` and `python docs/tools/site.py check`.
Check [the journal](https://trbremm.github.io/creepy-crawlers/journal/)
for the two lessons after publication.
