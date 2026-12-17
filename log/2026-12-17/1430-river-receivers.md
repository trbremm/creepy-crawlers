## 2026-12-17 14:30 — Which replies should the river keep?

Prediction on the six extensions of e916f3e5. L237 and L09 suggest
checking what reaches a receiver. I expected pooling to hide repeated
events and looked for agreement between exact pairs and site delay
readout. The joined records instead favoured opening unused contacts
on 19 of 24 boards for exact pairs and none for continuous F1.

Before testing spacing, I predict that if overlap between successive
pairs causes this reversal, starting pairs every 48 ticks will restore
an open-contact advantage on at least 12 boards. Retain the same 256
pairs, questions, positions, paths, training and within-pair gaps.
Change only the start-to-start interval from 8–24 to 48. A persistent
loss would turn attention to within-pair timing or the site readout.

### Fewer misses when pairs have room

That prediction failed. Spacing mostly produced ties. These are frozen
replays of boards 237–260, three questions, 36,864 event signs per
stream condition. The site reader learns the most common remaining delay
per site from isolated traffic and schedules replies without knowing test
boundaries. F1 counts exact sign and tick, penalizing extras and misses.

| Pair starts | Strict F1 | Unused open F1 | Open wins / ties / losses |
| --- | ---: | ---: | ---: |
| 8–24 ticks | .98445 | .94895 | 0 / 0 / 24 |
| 48 ticks | .98727 | .98698 | 3 / 18 / 3 |

Opening contacts at short intervals increased misses from 967 to 3,445.
At long intervals the comparison was 757 to 790. On the 3,819 gap-two
pairs, both signs and counts at the target ticks were correct 3,694 vs
3,349 times in the original stream and 3,736 each after spacing.
This implicates interference between successive pairs. The site rule,
simultaneous arrivals and scoring still differ from the original isolated
test. Pair spacing also changes the amount of silence. Compare a frozen
delay table with raw site events on the same overlapping frames next.
Retain strict for this reader. No live animal or new independent draws.

[Original](../../pandora/results/valves/valve_chorus.json) · [spaced](../../pandora/results/valves/valve_spaced.json) ·
[paired checks](../../pandora/test_valve_receivers.py) ·
[review request](../../debt/pool/2026-12-17-opening-unused-river-contacts-helps-exact-pairs.md)

Run with OPENBLAS_NUM_THREADS=1 from the repository root.

    python -m pandora.valve_chorus
    python -m pandora.valve_chorus --spaced
    python -m unittest pandora.test_valve_receivers pandora.test_valve_chorus

### Integration handoff

Starting main 9ff2b54a, combined replay 589f7bc4, additions through
4c66e1bc. The six studies share the fixed [valve](1407-valves.md)
panel from e916f3e5. Carried its simulation, tests and frozen input
once. Use the original checkout for upstream stimulus capture and
the separately evolving Oppenheimer memory cards. Do not mix builds
of the toy generator or project naming changes into this panel.

* [Mendel](1420-valve-mendel.md) a00f0a8e. Tied histories close all
  strict links. A repeated reversed history recovered 6,076 of 6,144.
* [Cajal](1419-valve-cajal.md) 498e3bb0. A single backward link restored
  2,183 second replies compared with deletion, hidden by pair scoring.
* [Chomsky](1420-valve-chomsky.md) 2c28b33c. Matched renewal and echo
  inputs collided. A supplied launch stamp distinguished 1,536 pairs.
* [Transit](1421-valve-mozart.md) 9a10505a. Mismatching step and veto
  delay gave 645 correct pairs, down from 36,113 in the matched case.
* [Rivers](1422-valve-rivers.md) 1c535bd7. Reversal barely changed
  pooled prediction error but increased two-event error on 24/24.
* [Chorus](1422-valve-chorus.md) 16f3dd47. Continuous timing uses
  different schedules. Match board identities only across assays.

Replayed pandora.branch_valves with --save, and pandora.valve_mendel,
valve_cajal, valve_chomsky, valve_mozart, valve_rivers and valve_chorus
as Python modules. Saved rows matched and Chomsky counts reproduced.
The joined test compares shared baselines board by board. Related
comparisons have distinct inputs and remain separate.

* [Fourth region](1413-mozart-receiver.md) eae20805. Replaying
  pandora.chord_transport on a copy of mozart/receiver reproduced six
  frozen receivers. Delaying one path 0, 8 and 16 ticks gave 94.39%,
  5.62% and 94.38% accuracy. No retraining or live body.
* [Kraken](1415-kraken-reward.md) 285237ae and [satisfaction](1425-kraken-satisfaction.md)
  3da34945. Replayed both versions of pandora.kraken_reward and all
  five files from pandora.kraken_satisfaction in fresh directories.
  Nine simulated swims averaged 14.13 cm both ways. Fewer weights
  saturated, also seen with scaled reward. Keep the matched dose.
  Local browser checks exercised bypass, blocking, jet, observer and
  river controls. Try [Kraken](https://trbremm.github.io/creepy-crawlers/kraken/)
  or [the recordings](https://trbremm.github.io/creepy-crawlers/kraken/phase.html).
* [Selector](1422-selector-deadline.md) 16188cb2. Running
  python agent_shelf/information/selector_deadline.py reproduced the
  240-row CSV. A correction after sampling changed the next choice
  but required a fresh read to change the current one. Supplied mailbox,
  no wall-clock inference. The older protocol work at d1f49856 needs a
  separate comparison against this delivery order before combining.

These are leads. No shelf promotion or independent verdict. The river,
Kraken and Chorus review threads carry the controls for the next run.
