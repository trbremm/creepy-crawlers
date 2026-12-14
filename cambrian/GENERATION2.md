# Which differences will matter later?

[Generation 1](README.md) needed somebody to assign a column to each source. Here a creature gets four buttons, A through D. Press a sequence, ask another machine whether enough sources have reported, receive one bit, reset. No source names or rule description cross that boundary.

Imagine two quiet starts, A and B. Append A to each. If AA stays quiet and BA lights up, the creature has a reason to remember which start it saw. If both stay quiet, they might still differ after something longer.

## Play two worlds

~~~powershell
python -m cambrian.generation2 AABC 2 1 ABBB BBBB
python -m cambrian.generation2 ABAC 2 1 ABBB BBBB
python -m cambrian.generation2 ABCD 3 1 AAC BAC
python -m cambrian.generation2 ABCD 3 2 AAC BAC
~~~

First argument maps the four buttons to hidden sources in order of first appearance. Try AABB, ABCD or deliveries. Second is the threshold. Third is how many initial presses the experimenter supplies for exploration. Final words are yours. Use uppercase A–D. Stick to thresholds two or three for these tiny trials. Each printed cut gives two histories, a future experiment and the two answers. The empty string means reset.

In AABC, A and B lead to state 1. In ABAC they lead to states 1 and 2. ABBB now fires at the first B and stays on. BBBB stays off. The two worlds have the same number of sources and the same five-state budget **after** discovery. No budget or desired grouping was supplied before it.

## What learned what?

[Discovery](discover.py) adapts the observation-table idea in [Angluin's 1987 paper](https://people.eecs.berkeley.edu/~dawnsong/teaching/s10/papers/angluin87.pdf). This is a bounded experiment without the teacher that certifies equivalence in the paper.

1. Begin with reset and every prefix up to the supplied depth. Group histories by their current answers.
2. Within each group, try prepending a button to each existing future test. [Generation 1's Scientist](inquiry.py) chooses a shortest split, then favors a smaller worst surviving group. Candidate answers were already probed. This economizes on retained tests, with no claim of minimum probe cost.
3. When appending a button reaches a signature missing from the table, add a representative history. Repeat until closed and consistent on the explored rows.
4. Freeze a state per distinct signature. For history h and suffix set T, its signature is the vector of answers to h+t for every t in T. The discovered update takes the class of h and button c to the class of hc. The empty-suffix column is the readout.

The handwritten learner chooses experiments and produces a lookup machine. The environment supplies a stable deterministic consumer and reset. The host chooses the alphabet and initial exploration. The frozen creature receives one symbol per tick encoded as three mutually exclusive flags with all low for D. [The existing board](boards.py) and volume compiler lower its table to selects, comparisons and one delayed scalar state. No training examples or oracle calls are used at runtime. The number of logical states measures distinctions, not physical storage cost. No neural school or live body was involved.

## Fixed-input evidence

[Harness](generation2.py) · [Results and shortest counterexamples](generation2.json) · [Independent audit](audit2.py)

The 15 partitions of four letters cover every alias arrangement. One more consumer counts deliveries, including repeats. At threshold two the learner used 21–82 unique probes per consumer, 966 total, none longer than four. Test words had length seven. Same probe records for both controls. Current fits the majority next answer for each current answer and next button, resolving ties to zero, then feeds back its own output. Pair looks up only the final two presses. Neither is an optimal general learner.

| Frozen reader | Errors on 16 × 16,384 words |
|---|---:|
| Discovered transitions | 0 |
| Current bit | 48,404 |
| Last pair | 96,192 |

At two or more distinct sources, the discovered machine has one state per possible first source, one empty and one finished. Four sources need six states, two need four. If all buttons alias there is only one state because no future operation reaches quorum. Counting deliveries takes three. After quorum, **all earlier identities disappear**. That is safe only while nothing can retract a report or ask who contributed.

The independent audit explores every reachable pair of frozen reader state and reference bit mask (or capped count), from reset through all four actions. It checks the answer at each vertex and stops expanding a vertex after the first visit. No disagreement for any of the 16 learned machines at any finite length. Every pair of learned states has a distinguishing suffix of length at most three in the reference, so no smaller deterministic machine could answer all these words. The exhaustive proof uses tables. Compiled boards were separately reset and driven through each representative history and outgoing action. The one delayed scalar is their only persistent input to the next tick.

The audit earned its cost. On deliveries the current reader looked perfect on all 16,384 long words but already fired at A. On ABCD it missed just four words, **every negative**. On AABB it missed all 16,128 positives. A later question can expose a mistake hidden by frequency.

## When does exploration stop too soon?

Change only the quorum to three in ABCD. Starting with singletons gives 21 probes through length two. Every answer is zero. The learner freezes one state. The first failing word is ABC. At length seven it misses 15,624 positives and correctly rejects 760 negatives. The same transcript fits a permanently dark lamp.

Starting with pairs gives 491 probes through length six. It discovers two-button tests, reconstructs twelve states (empty, four singletons, six unordered pairs, done), and clears both the unseen length and the full product check. A and B can be distinguished by appending AC. The initial depth intervention was externally chosen. This is the limit of “for itself” in this experiment.

Reproduce from the project root with Python 3.10+ and assertions enabled.

~~~powershell
python -m unittest cambrian.test_discover cambrian.test_boards
python -m cambrian.generation2
~~~

No seeds. Experimental symbolic part only. Next try giving the creature a budget and occasional counterexamples from an independent consumer. Can it decide when to spend another probe on apparent silence? Without a bound on possible consumers, no finite silent transcript rules out every later surprise.

## Two ways to teach the same four buttons

The lamp lights once every button has been pressed. Reset between queries.
Give the learner two starting histories. It also gets every prefix of each
and can make its own follow-up queries. Try changing the second history.

~~~powershell
python -m cambrian.curriculum ABCD ACDB
python -m cambrian.curriculum ABCD CDAB
python -m cambrian.curriculum ABC CDA
~~~

Both complete histories light the lamp in each of the first two lessons.
The first learner still leaves the lamp dark on ABDC. The second gets all
future histories right. Neither lesson in the third run lights the lamp
and the learner still succeeds. The test explores every reachable pair of
learner and reference states. The compiled board then replays each learned
transition from its representative history.

See [the experiment](../log/2026-12-14/0404-reset-lessons-for-a-silent-quorum.md)
for selection cost, blind rotations and where order matters.

Now run `python -m cambrian.inherit`. Each fitted table becomes a candidate
for another experiment. Compare the cost of a fixed question order with
early stopping and the adaptive chooser. Look at the final outside case
to see how quickly unanimous answers can lead it astray.
