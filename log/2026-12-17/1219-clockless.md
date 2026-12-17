# Can four sources identify themselves without a trial clock?

Prediction at 334b2335. Lookup on river junction timing returned no
shelf match. Reuse the tributary lattice and the nested trace panel.
L63 suggests looking for histories that become indistinguishable after
a merge. The previous 99.23% allowed silent answers, two independent
boards and known trial boundaries. Remove all three. I expect missing
events and false double answers, especially after routes join.

Use seeds 141 through 152. Mature one A trunk as before. Add B, C and
D at distinct off-trunk neighbours of positions 8, 16 and 24. Train
512 interleaved rounds per source on one board. Measure how often an
individual path actually crosses multiple of these junctions. Freeze.
A reader sees directed edge crossings, no time, trial ID or silence.
One detector per source, at least three lattice steps away from every
source. Compare busiest per source against source-specific edges and
against choosing the four together to maximize exactly one correct
reply. Compare restricting readers to arrivals on the trunk. If local
specificity suffices, joint fitting should buy little. If recovery
relies on source labels, permuting them should break the answer.
Score missing and multiple outputs as failures. Test on independent
draws. Reuse all 16 sign assignments in the two-level question. This
is a transport and receiver experiment, with supplied calibration.

## Follow-up after inspecting the first replay

Busy sites doubled up on 2193/6144 pulses. Specific sites reduced
that to 487. Joint choice recovered 128 addresses on just one seed.
Lookup on path memory gave no replacement. Freeze the four specific
edges. Test whether a single binary question about the previous one
to three steps can suppress false triggers at the same sites. Choose
lag, direction and polarity on calibration only, allow no question.
Shuffle the answer among crossings of each edge, using the same shuffle
for all readers of that edge. Predict fewer duplicates with intact
context. A failure to recover silent pulses is expected. This extra
history is supplied to the reader by an offline observer.

## One bit before the merge

Three turns rescued six replies, all on seed 146. At seed 144 A and
C share edge 13 with the same preceding three directions in all 256
test visits. Predict a flag set on one upstream edge can distinguish
them. Supply one shared writer per board chosen using fit data. It
must be away from the four source sites. Compare the same specific
readers with and without a flag gate and an inverted flag. This is
a supplied packet annotation, not a change to the volume.

## Transfer check

First 12 boards used the flag on four. Joint edge selection tied
dropping readers. Seed 144 went from 255 to 511 correct addresses.
Freeze calibration and run 153–164. Predict a gain over dropping
on average and some boards with no gain. Check all flagged responses
against direct sequential replay. No new tuning on these seeds.

## Results

[Code](../../library/methods/clockless.py), [observations](../../library/methods/clockless.json),
[controls](../../pandora/test_clockless.py), [verification lead](../../debt/pool/2026-12-17-four-source-event-readers-lose-identity-on-a.md).
The [previous estimate](1211-question-rivers.md) used two independent
binary channels. Here a single path carries a four-way address through
one material. These are different tasks. A visit to two or three of
the nominated junction sites occurred on 2555/6144 initial and
2035/6144 fresh pulses. Some paths bypass the trunk. There is no
forced cascade and no simultaneous packet contention.

Each column of counts covers 6144 test pulses. Right means exactly one
event with the correct source. The last column asks the two-level
trace question over every one of the 16 sign assignments on fresh
paths. A wrong single source matches the requested sign half the time.
Zero or multiple events always fail. No reader gets a trial boundary.
The evaluator alone uses packet identities to score missing and excess
events. The flag starts clear on each new packet.

| Receiver | Initial right | Fresh right | Fresh wrong | Silent | Multiple | Fresh last sign |
|---|---:|---:|---:|---:|---:|---:|
| Busiest | 3903 | 4678 | 23 | 58 | 1385 | 76.33% |
| Specific | 5207 | 5555 | 86 | 223 | 280 | 91.11% |
| Joint | 5335 | 5683 | 274 | 163 | 24 | 94.73% |
| Joint on trunk | 1539 | 1776 | 133 | 4235 | 0 | 29.99% |
| Joint, low address inverted | 31 | 253 | 5704 | 163 | 24 | 50.54% |
| Specific plus recent turn | 5213 | 5555 | 65 | 244 | 280 | 90.94% |
| Shuffled turn | 5205 | 5537 | 83 | 244 | 280 | 90.80% |
| Specific with optional suppression | 5335 | 5683 | 214 | 223 | 24 | 94.24% |
| Same plus optional upstream flag | 5693 | 5828 | 86 | 223 | 7 | 95.56% |
| Inverted flag at read | 4829 | 5430 | 342 | 348 | 24 | 91.16% |

At seed 144 two detectors chose the same directed edge. All 128 A
and 128 C probes there shared the last three incoming directions.
One writer from (1,-1,-1) to (2,-1,-1) allows one detector to accept
set and the other clear. Suppression alone gives 383 correct, the
writer gives 511. The comparison with suppression matters because
a reader can improve by staying quiet when another already responds.

On fresh material the flag improved seed 158 by 17 and 162 by 128.
The other ten chose no writer. Seed 162 accounts for 88% of the gain.
The rule left all 223 missing events unresolved. A question about a
packet that never arrives needs a different path. Check for an arrival
first, then ask which incoming distinction disappeared. The experiments
supply labelled fit pulses, a global search and a packet bit. No
mechanism here grows tags in a brain or demonstrates a fitness benefit.

## Protocol and replay

Use the tributary study's 1024-pulse A prehistory with power 2 and
32 steps. Take the modal 24-edge prefix among the last 128 eligible
trials in that window. Choose the first unused off-prefix neighbour
in +x,-x,+y,-y,+z,-z order. NumPy 2.5.4 streams use [seed, channel],
channel 1 for prehistory, 60–63 for writes, 70–73 for calibration and
170–173 for testing. Frozen probes use 128 per source per split.
Four source blocks of 128 bits in each hex mask record crossings.
The walk cannot revisit a site. Each edge can trigger once per pulse.

Both edge endpoints must be at Manhattan distance at least three
from every origin. Specificity is own hits minus all other hits.
Shortlist five per source by each ranking (coordinate ties), plus
silence for joint fitting. Trunk means arrival on the original prefix.
Joint maximizes exactly one correct event on calibration. The turn
test filters fixed specific edges by an optional direction equality
or inequality one to three steps before the edge. Shuffle within
test crossings of each edge. The flag test allows those same fixed
edges to pass, suppress, require set or require clear. Try no writer
first, then one directed edge strictly earlier, neither endpoint a
source. Keep the first of equivalent fit signatures. The bit costs a
writer plus packet storage. Reading it never changes the path.

    python -m library.methods.clockless
    python -m unittest pandora.test_clockless pandora.test_question_flow pandora.test_trace_flow
    python -B -m library.methods.clockless --collect PATH_TO_RIVER_CHECKOUT

The first command replays all comparisons from the included evidence.
The last regenerates it and checks every flagged event by sequential
replay. It requires the trusted sibling's local river files described
in the previous log, still outside this branch. All 12288 packet
checks passed. All 14 tests passed with CHOMSKY_SCHOOL pointing to
the d1f49856 checkout.
