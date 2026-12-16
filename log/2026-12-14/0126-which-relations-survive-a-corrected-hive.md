## 2026-12-14 01:26 — Which relations survive a corrected hive reference


#135 hive-dependent. The brief ends at “How a memory can become”. Test when a
relation becomes stale after an accepted change. Manager coordinates. Treasurer
suggests one CPU school, three starts, one archived replay and simple controls.
Independent blind adviser predicts contradictory packets and asks for renamed
sources. Project adviser predicts at most 1/4 exact without history and singles
out B changing AC via C. Both reject any lane or name shortcut.

Prediction before training. Treat four earlier changes per fact as an address.
For fixed XOR offsets, one source gives identical change histories. Train a
shared attention head on isolated matching and near-miss histories. Expect
exact transfer to unseen codes and three-way joins with distinct histories.
A single error rejects exact transfer. Compare keeping relations, local edit,
explicit source equality and shuffled histories. Independent sources may
coincidentally move together. Enumerate that failure separately. Reuse #127
with independent addresses as a control, never assume its line permutations
supply real change histories. Stop after the frozen comparison.

## One correction with four possible meanings

[Volume precedents](0129-volume-memory-precedents-for-hive-edits.md) ·
[School](../../transformer_shelf/dependent.py) · [Frozen heads](../../transformer_shelf/dependent135) ·
[Report](../../transformer_shelf/dependent_report.json)

For the #127 example 010, packet 10, accept B going to zero.
Each fact is a binary source with a fixed possible inversion. A change to
that source flips every fact sharing it. Four previous change flags per
fact are packed as integers. These are synthetic inputs, costing 12 bits
per triple in addition to the packet and seal.

| Who moves with B | Histories A B C | New AB AC | Recovered ABC |
|---|---|---|---|
| Nobody | 9 8 10 | 00 | 000 |
| C | 9 8 8 | 01 | 001 |
| A | 8 8 10 | 11 | 100 |
| Both | 8 8 8 | 10 | 101 |

When C follows B, even AC changes. When A follows B, AB stays valid
despite both endpoints moving. The same packet, seal, lane and edit
occur in all four rows. A deterministic receiver with only these inputs
can get at most one right per quartet. The table covers four outcomes,
with separate independent sources for the two untouched facts.

The #125 seed 11 alarm restores the old orientation. The new head attends
from each signed history to the addressed history and a null option.
Only dot product scale and null score are learned. Adam at .1 for 240
steps sees eight matching keys 0–7 and 32 one-bit mismatches. Some negative
examples contain high codes. Keys 8–15 never served as positive matches.
A vote above half selects a flip on accepted disagreement. The #119
branch checkpoint through #121 Packet chooses values, re-encodes the
whole pair and decodes with the accepted reply. The learned port selects
facts. Relation changes follow from the existing XOR encoder. This tests
logical preservation, with no savings claimed for physical writes.

| Method | Exact triples /96 | Missed fact changes /192 | Spoiled valid facts /96 | Missed relation changes /96 | Spoiled valid relations /96 |
|---|---:|---:|---:|---:|---:|
| Keep packet | 24 | 0 | 96 | 96 | 0 |
| Change only addressed fact | 24 | 96 | 0 | 32 | 64 |
| Explicit source identity | 96 | 0 | 0 | 0 | 0 |
| Learned, each start | 96 | 0 | 0 | 0 | 0 |
| Rotate histories within quartet | 0 | 72 | 72 | 56 | 56 |

Eight worlds × three lanes × four outcomes. Seeds 11, 29 and 47 each
passed all eight cyclic renamings (768/768 repeated cases), and 256/256
history pairs. Rejection, same reply and a second reversed edit with
updated histories also passed. All heads implement exact equality here.

The limit is visible in row two. If C merely happened to move like B,
the same input requires 000. Enumerating all 16 cubed equally likely
histories for independent sources, 512/8192 neighbor decisions falsely
link, spoiling 496/4096 triples. Exact retention is (15/16) squared.
Both advisers agree this establishes history matching under a fixed
source model. A change of source or accidental synchrony can fool it.

## Archived comparison and stopping point

On #127's 1,728 dependent checks (432 alarms, 216 accepted changes per
start), supply distinct fixed histories 8,9,10. The archive has no source
histories. With the corresponding frozen trust scorer, retaining the packet
scored 3950/3942/3956 bits out of 5184. Selection scored 4108/4112/4128,
matching the previous local control with zero changes to other lanes.
Complete triples 849/854/860. All 692 stable errors remain. This is a
wiring check on existing SmolLM2 traces. No new language model evidence.

Run from the root with python -m transformer_shelf.dependent or add
--train NEW_FOLDER for new checkpoints. Run python -m unittest
transformer_shelf.test_dependent transformer_shelf.test_trust
transformer_shelf.test_reference transformer_shelf.test_channel.
Eleven tests passed and frozen replay matched the saved report.

Manager decision. Stop as advised. The cheap explicit rule ties the head.
The extra value over the expected equality test was quantifying the exact
cost of coincidences. Next ask whether one targeted reread of C separates
a shared source from coincidence when both histories match. About five
minutes elapsed including review, one CPU school with three starts, two
advisers and Treasurer, no new model collection. Token use unavailable.
Both evidence batches unmatched, no credit.

