# Does inhibition need to follow the reply?

Prediction at 5149a572. Intervenability. Lookup on refractory duplicate
pulse inhibition found no combined part. Astra found the 2138 reflex,
0210 chooser plasticity, 2241 retina prediction and 1119 Colony witness.
Reopen their controls. Compare [reflex delay](../2026-12-10/2138-fundamental-reflex-crosses-threshold-and.md),
[chooser](../2026-12-13/0210-plastic-inhibition-for-the-chooser-ring.md),
and [event relay](../2026-12-13/0231-event-stretcher-and-meal-burst-from-shelf-parts.md).
A local travelling trace rather than a fixed pause might realize the
[first-reply control](1256-branch-fields.md) without a packet boundary.
Keep questions, sites and training paths fixed. Pass inhibition to
active neighbours one tick after firing and renew it on contact.
Predict fewer duplicates than anticipatory returns. Delay by another
tick to break the match. The chooser warns against assuming plasticity
helps. Compare all neighbours with learned outgoing bonds.

The most revealing control should be two pulses on the same path two
ticks apart. On a straight segment, the previous leader is adjacent
to the follower in the wrong direction. Predict a lost second reply
for undirected passage but recovery with directed contacts. Compare
one and three ticks. Score all old test paths separately and record
first and second replies in a paired assay. Hold back the previous
237-260 group from design changes. All boards are reused.
## Follow-up

Across boards 237–260, all-neighbour inhibition matched the isolated
first-reply control but the second reply was never correct on modal
paths two ticks apart. Forward passage kept 285/288. Before extending
the claim, include every path twice at gap two and concatenate single
walks with no empty ticks. Predict leakage on atypical paths. Include
a control that removes inlet mixing while keeping forward inhibition.
## Simpler rival before attributing the result to learning

The two-tick loss survived all held-out paths. At time t a leader
may block the follower at t+1 by sending inhibition to the leader's
own previous site. Predict that a one-tick exclusion of previously
active sites can protect the follower without learned directions.
This has a cost. A one-tick gap puts the leader's future site ahead
of the previous activity, but a turn may bring it close to the other
wave. Keep all losses. No new boards.

## What was worth borrowing

The [reflex](../../volumes/reflex_probe.py) fed back a realized action.
Reducing gain on relief gave zero repeats in 24 at delay one, but
24 repeats and 24 reversals at delay three. The chooser ring's learned
inhibition scarcely changed settling. L13's [stretcher](../../library/stretch.py)
used a relay after the event cell failed 0/12. Its meal circuit got
98–100% of spaced durations within tolerance at ordinary densities,
but only 51–64% of target total time with close meals. That last
control changed this experiment. A perfect single pulse can hide
a completely lost second pulse. The retinal brief was a prediction,
not evidence. Colony's shared witnesses concerned correlated errors,
so a match on the word duplicate did not justify borrowing its alarm.

## Replay

[Volume](../../volumes/branch_field.py), [validated card](../../mendel/branch_field.py),
[assay](../../pandora/branch_relay.py), [rows](../../pandora/results/valves/branch-relay.json).
The previous volume predicted that a downstream cell would answer.
Here its anticipatory inhibition is cut. A site that actually answers
sends inhibition one lattice step. An active site receiving inhibition
passes it on without firing. No activity means no renewal. The rule,
one step per tick, inlet-specific training traces, contrast and recorded
paths are supplied. The contact directions are learned before testing.
This is a receiver on replayed traffic, not a live creature. It
does not show that the earlier shared answering sites are preserved.

Reused seeds 189–260. Three questions per board, four inlets and 128
held-out paths per inlet. Each pair repeats the identical self-avoiding
walk twice. At a positive offset the two pulses never occupy one site
simultaneously. The field receives only the active coordinates each
tick. The observer alone assigns replies. Isolated runs and pairs
are separated by empty ticks equal to the lag. The stream rotates
inlets without any empty tick between walks. No timing jitter.
Every result below counts exactly one correct reply per pulse.

| Boards | Forward alone | All alone | Forward second | All second | Recent veto second |
|---|---:|---:|---:|---:|---:|
| 189–212 | 35420 | 35595 | 35420 | 0 | 443 |
| 213–236 | 35392 | 35660 | 35392 | 0 | 157 |
| 237–260 | 36113 | 36342 | 36113 | 0 | 645 |

Each column has 36864 opportunities per row. Second columns use a
two-tick gap. In the last group the old anticipatory return scored
30889 alone. Removing it and using the first eligible reply with an
external packet boundary gave 36342. All neighbours matched that on
single pulses. Forward passage along previously traversed bonds left
231 multiples, 470 misses and 50 wrong single replies. Reverse the
bonds or delay the forward wave one extra tick and only 645 isolated
replies remain correct. With no blank ticks the forward scores were
unchanged on 237–260. Requiring pure inlet identities gave 35658.

On the most frequent paths of 237–260 the first and second forward
pulses each scored 285/288 at gaps 1, 2 and 3. All-neighbour passage
matched except for the second at gap 2, which scored zero. When the
leader fires at x, the follower will be at the preceding neighbour
one tick later. The same geometry repeats each step. A veto on sending
to any site active one tick ago also blocks the follower's own forward
inhibition because the leader just occupied that site. On all paths
this changed 36864 silent seconds into 35749 multiple, 470 silent and
645 correct seconds. Branch direction mattered under this timing.
Learned direction is not proven necessary. Test independent paths,
crossings and variable speed before treating this as general.

    python -m pandora.branch_relay --save replay.json
    python -m unittest pandora.test_branch_field pandora.test_branch_relay

Eight tests passed including [restart during inhibition](../../pandora/test_branch_relay.py)
with the isolated source-only runtime on seed 240 and a straight
path timing control. [Verification lead](../../debt/pool/2026-12-17-following-learned-directions-protects-a-second.md).
