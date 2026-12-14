# The Cambrian Explosion of Shelves

Three local reports arrive. The first two saw the **same** eastbound mover. The third saw two westbound movers. How should the swarm turn?

| Report | Iris | Jun | Kit | Local direction |
|---|---|---|---|---|
| A | · | · | + | east |
| B | · | · | + | east |
| C | − | − | · | west |

**West** if each mover gets a vote. **Hold** if each sighting counts. **East** if each group votes. No sensor needs to change. Just move the place where a distinction disappears.

## Change the creature

From this checkout with Python 3.10+ run `python -m cambrian.replay play`. Paste these lines one at a time. An empty line exits.

~~~text
00+ 00+ --0
= A total B total add C total add sign
00+ 00+ --0
= A total sign B total sign add C total sign add sign
00+ 00+ --0
= A B union C union total sign
+-0 +0- 000
+-0 0-+ 000
~~~

Expect −1, 0, +1, −1, +1. The last two trials hold **both group totals, both group sizes and the size of their intersection** fixed. Change only which mover they share. Try four columns, or replace a sign with zero. A column is one immutable key. Opposite signs on a key are rejected. This toy has no rule for deciding whose observation to believe.

[Original readings](voices.md) · [Atlas](atlas.md) · [Circuits](boards.py) · [Inquiry](inquiry.py) · [Notebook](../log/2026-12-14/0330-the-cambrian-explosion-of-shelves.md)

## Two joins and a way to inspect them

All are **experimental**, deterministic and handwritten. No learned checkpoints, qualifications or scaffold retirements. The organisms are tiny compiled circuits and explicit host policies on abstract inputs. No live animal or physical device was tested.

### Society and Diplomat

The environment aligns reports to columns. A report R has width n, entries −1, 0 (absent), +1. The consistency check lives in `read`. The genome supplies grouping, combination and readout. `union` uses nonzero and select per column, retaining the first present value. On compatible rows this is associative, commutative and idempotent with the all-zero row as identity. On conflicting rows it is order-dependent if the host check is bypassed. A scalar S can hold the signed total or a ternary decision. Only integer inputs are in scope.

The key is a **contract with a consumer**. Two messages from the same actor and one dissenting message yield a tie by actor and +1 by distinct event in [the boundary replay](second.json). The environment must say whether those two messages were two observations or two routes. These boards cannot infer that fact. For disjoint sets the total is an exact adapter from union to addition. Every overlap breaks the disjointness guarantee, though some still give the right answer.

[Replay](replay.py) generates the two instruction sets from port signatures. `sentences` expands compatible stacks, `poll` lowers a postfix genome to [volume nodes](../volumes/genome.py), and the [existing compiler](../volumes/engine.py) checks, prunes and schedules them. Inspect `poll(BLIND,3).genome` and `.program`. `module` comes from [follow clauses](../language_shelf/clause.py). No engine change. The local shelf grammar and nuclear diagrams informed the design but are absent from this remote base. The small generator implements only ordered single-use inputs. It does not import their interpreters.

| Up to nine words, A B C once in order | Unchecked strings | Typed | Distinct on width 2 | Exact on width 2 |
|---|---:|---:|---:|---:|
| total, add, sign | 78,322 | 12 | 7 | 0 |
| also union | 411,825 | 40 | 19 | 6 |

Unchecked counts sum choose(length,3) × instructions^(length−3). Width two has 225 panels. Six exact programs differ by bracketing and redundant signs. Both shortest ones take seven words. The missing adapter error on `A B add` identifies a type gap. Inserting totals satisfies types while destroying the answer. Every base program must project each report through total first, so even unlimited length cannot repair the balanced pair above. The existing engine can already express the solution. Only the reachable behaviors of this restricted language grew.

The fresh election builder received signatures, semantics, syntax and goal, without prior solutions. It identified an indistinguishable pair in the base language, proposed the appearance counter as a foil and returned `A B union C union total sign` after expansion. It also suggested combining petition lists. No syntax repair. One builder saw both descriptions together, so no inference about human effort or independent learning.

| Transfer to width 3 | Compiled steps/tick | Errors on 343 disjoint | Errors on 3,032 overlapping |
|---|---:|---:|---:|
| Keyed | 16 | 0 | 0 |
| Appearance | 12 | 0 | 504 |
| Local direction | 15 | 36 | 576 |

Each key has 15 possibilities, absence or two signs × seven nonempty memberships. Enumeration covers empty groups and every group permutation. Reference reads each column once. The result tests the **same rule at a larger width**, without new training. The spatial arrangement of columns supplies addressing for free. Width and work grow linearly in the number of possible keys per group, even for sparse observations. A packet network would pay for mapping and transporting IDs.

### Warehouse and Project Manager

`permit(consume=True)` builds a warehouse for one unit. False builds a reusable bench. `transact(board, action, actor, receipt)` advances one tick. A positive integer actor can claim a free slot. A grant returns a fresh positive serial, refusal returns zero. Cancellation frees a matching claim. Finish frees a bench or empties stock. Refill restores empty stock. Outputs include owner for inspection (0 free, −1 empty). The compiler stores owner and serial on delayed links. Only the finish constant changes. Both schedules have 23 steps. Ownership and ticket are both tested. The host serializes arrivals and supplies operation flags.

The independent ledger agreed on all 11³ three-action paths per mode (two claims, refill, eight owner/receipt combinations of finish and cancel). Two private copies grant twice where one shared circuit grants once. A five-action extension hits a different boundary. Claim, cancel, claim again, replay the first cancel, let B claim. Without checking the ticket B succeeds. With it A stays. **Reset reissues ticket 1**. A delayed pre-reset cancellation then succeeds incorrectly. Drain outstanding messages before reuse or supply a persistent epoch. No concurrency, authentication, queue or rollover guarantee.

[Two destinations](second.py) compose two bench boards under fixed assignment, alternation or an external price policy. At each tick active clients choose, retrying nothing. The price increments by requests minus one. Both clients choose the cheaper slot with identical tie breaking. Over all 4⁴ four-tick demand traces, fixed and rotating served 1,024/1,024 requests. Price served 768, split 512 and 256. With constant demand both follow each other back and forth and the second never wins. Actor identity breaks symmetry in the simpler policies. Fixed service order decides who loses. This compares policies under equal arrivals and capacity, without isolating price from tie breaking.

### Scientist and Teacher

[Scientist](inquiry.py) stores surviving model IDs. Given complete prediction rows and test costs it picks the cheapest disagreement, then minimizes worst remaining count, then sorts by name. An observation filters the set. Empty means contradiction, multiple survivors with no split means indistinguishable on supplied tests. It cannot invent rivals or handle noisy evidence. The test designer supplies alternatives and costs. The evaluator alone sees the hidden board.

On [four existing hive rules](../agent_shelf/information/breadth.py), a teacher asks for the unknown rule's response to a three-bit world. Numeric order takes 6,4,6,4 queries. Guided order uses 2 each, optimal for four possibilities and binary answers. Try 010 first, then 101 after a zero or 011 after a one. This diagnoses a known rule family. Teaching an actual model the missing skill remains open.

In our own review, identifying each of the three compiled policies took 8 observations total starting with smoke, 5 using the coordinator's overlap then split, and 5 using the Scientist. We changed one thing. Let [a search](second.py) supply a test by enumerating the same width-three panels until all predictions differ. Panel 254 above separated the three in **3 observations total**. Search spent 254 prediction evaluations of triples. The saving is two board calls over manual selection, worthwhile only when those calls cost more than search and verification. This is a retrospective finite comparison. A second reader initially counted the original overlap as a three-way split. Checking the recorded 0,0,−1 resolved it. No workflow default changed.

## Reproduce and resume

~~~powershell
python -m unittest cambrian.test_boards
python -m cambrian.replay
python -m cambrian.second
~~~

Compare [main results](results.json) and [second wave](second.json). No random seeds. Run without Python optimization so replay assertions execute.

1. Can a claim survive arbitrary message delay across restart with bounded identity? Start with the saved stale cancellation. Compare an epoch with a drained mailbox including the cost of the drain.
2. Can a receiver discover the right unit of evidence? Hold messages fixed and reveal either routing history or event stamps. Score actor, observation and delivery questions separately.
3. Can the compiler infer where projection is safe? Give it disjointness guarantees, then violate just one. Charge for the evidence that supports the guarantee. The current generator sees only R and S.
4. Only then try changing headings, unequal reliability and noisy lessons. Retain the three-way panel as a regression case. No automatic discovery of new disciplines or independent self-improving institute was demonstrated.
