# Which silences must a gene remember?

[Open Silence](../docs/grammar/index.html#silence) · [Learner and verifier](../docs/grammar/memory.js) · [Results and rejected tables](memory_results.json)

Press **Discover memory & fold**. The first cue is **unless**. Change it to **feedLight**, then **feedBeetle**. Repeat after **stop**. The new gene runs its own table. Expand the future probes to see how it separated histories. Restore the shelf, add one tick of delay, then discover memory again.

Each cue supplies one complete tick. Writes arrive with everyone hungry. The beetle follows the light unconditionally on **follow**, conditionally on **unless** and ends pursuit on **stop**. The other cues contain no words. **hungry** sets all three hunger bits, **feedLight** clears just the light's bit and **feedBeetle** clears just the beetle's. These are fresh settings on each tick.

| History | Follow | New words | Feed light only | Feed beetle only |
|---|---:|---:|---:|---:|
| Unless hungry | 1 | 0 | 0 | 1 |
| No longer | 1 | 0 | 0 | 0 |

The same current answer fails as memory. The same next event would need to produce both 1 and 0 from that answer. One bit suffices when these are the only two writes. The stopped history can share a state with cold start. When no permitted event feeds the beetle, all replies in this smaller universe are zero and the bit disappears.

## What the learner had

The existing [clause compiler](../language_shelf/clause.py) supplies the behaviour, including the reference parser. [Export](clauses.py) walks its finite reachable graph, retaining private states and projecting the visible output to pursuit alone. The older [memory analysis](../language_shelf/check.py) had already found five action classes with full state access. The new experiment asks whether an observer can produce an executable replacement from experiments.

The learner receives the number of input choices and a function that resets, replays a list of integers and returns only the final bit. It never reads labels, compiled registers, the source state count, or the expected number of classes. It starts with empty history and each one-event history in one group. For every candidate pair against its group representative, try each event alone and before the probes found so far. A conflicting last bit adds a probe. Group histories by their answers and add representatives for unseen successor signatures. When this stabilizes, emit one row per state and input with the immediate answer and successor group. The generator supplies the alphabet, reset, deterministic clock, memory cells, search procedure and a chosen readout. The names of the groups are our interpretation.

A separate verifier sees all compiled registers. It explores reachable pairs of original and candidate states from reset in breadth-first order. Any difference rejects that table. One retry may use the prefixes of its shortest failing input sequence. The learner receives the events alone. A second failure blocks promotion. The accepted part runs without the source. It saves the source tree and definitions as inspectable provenance. Browser limits are 64 event combinations, 128 inferred states, 150,000 learner ticks and 250,000 verification ticks per attempt. Exceeding a budget stops the fold.

## Results

| Available events and reader | Minimum states | Learner replays | Replayed ticks | Verified transitions |
|---|---:|---:|---:|---:|
| Two quiet writes, no beetle meal | 1 | 20 | 36 | 12 |
| Two quiet writes, meal possible | 2 | 55 | 130 | 25 |
| Add unconditional follow, no beetle meal | 2 | 55 | 130 | 25 |
| All six toy cues | 3 | 114 | 294 | 36 |
| Six cues, report previous tick | 4 | 114 + 213 | 330 + 810 | 36 |
| 36 sentence writes and eight blank hunger settings | 5 | 9,724 | 27,148 | 1,364 |

Counts are cache misses per learning attempt, excluding the verifier and the separate failed one-step control. The wide task covered six ordered pairs, two voices and three modes, all written hungry. The five classes correspond to always on, always off and dependence on one of three hunger sources. It covered 31 reachable compiler states. Each row passed a separate Python product check against the original compiler and exactly matched its minimum from [partition refinement](../volumes/memory_classes.py). These are exhaustive finite transition checks. They say nothing about untested words, different readers, arbitrary delays or preservation of internal edits.

## The interesting failure

With one tick of delay, one-step probes made two groups after 48 queries. The verifier rejected **unless → feedBeetle → hungry**. Longer probes alone made three groups but still failed. On **unless → feedBeetle → hungry → hungry** the last answer should be 0. The proposed gene returned 1.

The missing history was a conditional pursuit that had just resumed. It and unconditional pursuit both had a 1 waiting for delivery. After seeing prefixes of the verifier's failing sequence, the learner found that two consecutive hungry ticks distinguish them. Its fourth state retained that difference. This is a case where discovering which past to try mattered as much as choosing the next question. The successful delayed run used verifier feedback. No claim that bounded black-box probing proves equivalence unaided.

## Replay from the repository root

~~~powershell
python -m shelf_grammar.clauses
node shelf_grammar/memory.cjs
python -m shelf_grammar.clauses --verify
python shelf_grammar/page.py
~~~

The last check uses Playwright and Chrome. The first three regenerate the source fixtures, run discovery and check the emitted genes. The original grammar core and production compiler are unchanged.
