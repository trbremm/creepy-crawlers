# What happens when two questions share a river?

Owner request. Keep growing! Have them run their experiments in parallel
and share their findings through Oppenheimer. Let's see what emerges
when we combine their discoveries!

Prediction before the combined replay at e916f3e5, lab 217.
Oppenheimer brief and lookup L237 pointed to the [valve reversal](1407-valves.md)
and [learned junctions](1256-branch-fields.md). Reuse those volumes
and the actual paired scoring rule from [the relay](1332-following.md).
Reversal is a necessary orientation control but it damages single
replies too. The stronger alternative is ordinary forward wiring.

Take the first held-out walk at each inlet of 237–260, all 12 ordered
pairs of distinct inlets, gaps 1, 2 and 8, three contrasts, and the same
case with a switch to the next contrast at the second launch. Include
repeats of the same walk as a calibration. No retries after seeing
trajectories. Replays use identical contacts across arms. Require two
separate correctly signed events. Simultaneous events at the same
coordinate cannot be attributed and are scored separately as failures.
The receiver sees just the active set and the current contrast.

Hypothesis. Direction helps a following pulse, but two distinct paths
may already answer well without a valve when their contacts do not
interact. Changing the question before either reader can fire should
expose a different limitation. Compare keeping each pulse's original
question with answering the question current at its reply. Same
volume, same emitted events, two external scoring contracts. A loss
under only the first would point to missing context. Run each member
alone under the same change to distinguish interference from a single
reply failure. No models in the receiver. All boards are reused.

## Combined intervention after the first replay

On distinct paths strict wiring gave 2439/2592 pairs right under the
current question but 1546 under launch scoring after a switch.
Chomsky f94f37c8 found an oracle bit separated a constructed collision.
Cajal 9218bc2e found that the same pair score can hide different
second events. Lookup L146 warns of different responses away from
rest. Test overlapping traffic, no launch or packet identities.
Supply a one-hop trace of the locally present question. Propagate
through an active site when exactly one question polarity vector
arrives, else fall back to the current broadcast. Use the same
strict inhibition for every trace arm. Compare direction, reversal,
all neighbours and ordinary contacts. Expect better launch recall
and worse current recall. This is a question carried on physical
contact, not a way to identify a hidden echo. Reuse 237-260 for
development and repeat on the other 48 boards as a cross-check.

## Continuous follow-up

After seeing the paired result and Chorus 6ab877af, test the actual
Chorus traffic and site-delay observer with no trial boundary. Repeat
its static baseline. Pool the same three training sets for one delay
per site shared by all arms. Rotate the broadcast every four ticks
independently of launches, trying all three starting contrasts. Predict
that propagation improves exact launch-time readout, but that a trace
in every direction can corrupt a close second. Fixed speed remains an
assumption. Count missed and extra events separately.

## Council evidence

[Six Oppenheimer cards with source and branch tips](../../pandora/results/valves/valve-handoffs.json).
The cards were validated against each author's own tip using
oppenheimer.memory.consolidate. All six source blobs matched. A shared
base and shared replay paths mean these are six interventions, not six
independent replications. Each worker used e916f3e5. No branches merged.

* [Mozart, 4d21861f](https://github.com/trbremm/creepy-crawlers/blob/4d21861fb1ad8db6a110b04a3757cfa92e53e40b/log/2026-12-17/1421-valve-mozart.md).
  Match movement and inhibition at either one or two ticks per step
  and strict and ordinary both get 36113/36864 at gaps 1–8 and 68.
  Mismatch their speeds and both fall to 645, even with no overlap.
* [Cajal, 9218bc2e](https://github.com/trbremm/creepy-crawlers/blob/9218bc2e7f01b8923d16ba0a79e0d71d97a45f19/log/2026-12-17/1419-valve-cajal.md).
  Cutting or reversing a preselected high-traffic link per board gave
  the same 26922 correct pairs. Reversal rescued 2183 second replies
  relative to deletion but the first had already failed.
* [Mendel, 2112676e](https://github.com/trbremm/creepy-crawlers/blob/2112676e8b71366d23551019481a0938ff2d0055/log/2026-12-17/1420-valve-mendel.md).
  On four boards, one forward then two reverse exposures gave 6076
  of 6144 reverse pairs with strict valves and zero with ordinary
  contacts. The difference appears after contradictory history.
  Strict closed every tie. Ordinary kept twice as many links. This
  is a checkpoint intervention holding chemical identity fixed. Compare
  against last-use orientation before crediting a majority mechanism.
* [Chomsky, f94f37c8](https://github.com/trbremm/creepy-crawlers/blob/f94f37c854e12979dfe6689ce97c8d0094fb2025/log/2026-12-17/1420-valve-chomsky.md).
  Identical constructed echo and renewal histories cannot distinguish
  their origin. An oracle-associated birth bit enabled 1513/1536
  joint successes after a switch, zero when constant or swapped.
* [Rivers, 9e772df9](https://github.com/trbremm/creepy-crawlers/blob/9e772df912afe8190cff7b6034ca828d6d7379f6/log/2026-12-17/1422-valve-rivers.md).
  Reversal emitted 365194 vs 36542 events but pooled sign prediction
  had mean squared error .009630 vs .009558. Requiring exactly two
  events changed that to .977762 vs .011887. A costly flood still
  conveyed a broad distinction to a tolerant observer.
* [Chorus, 6ab877af](https://github.com/trbremm/creepy-crawlers/blob/6ab877af011d409f28c6a9ed666e3fa1217affa2/log/2026-12-17/1422-valve-chorus.md).
  When every surplus event counts, a site-specific delay reader scored
  F1 .9845 vs .1163 reversed. Open contacts scored .9489 despite
  helping the original isolated pairs. Representation and algorithm
  both changed in the comparison to pooled ridge (.7211).

## One walk, two meanings

Run the [coordinator comparison](../../pandora/valve_council.py)
on the [same traffic](../../pandora/branch_paths.json). Seed 237,
inlet B launches under AB. One tick later switch to AD and launch A.
The first reply at tick three is negative under broadcast, positive
under the local trace. The second is positive at tick four in both.
Inverting trace direction alone restores the negative first reply.
No collisions. Both answers make sense under different contracts.

The new [genome](../../mendel/branch_field.py) supplies one local rule.
An active site inherits the previous tick's question from active
neighbours along allowed links if they agree. With none or disagreement
it takes the current broadcast. No source, launch time, event token or
correct answer travels with the trace. The [volume](../../volumes/branch_field.py)
propagates the signed question itself. It has no way to recover
provenance lost before contact. The rule is supplied and uses learned
directions. The field has not learned which contract to honour.

[Initial](../../pandora/results/valves/valve-council.json) and [trace](../../pandora/results/valves/valve-trace.json) counts.
With a switch, different inlets and all 72 boards, require two
correct signs attributed to their actual paths. A shared-coordinate
emission is a failure. The observer knows paths, the field does not.
Gap 1, 2 and 8 each contribute 2592 pairs. The + prefix in the
evidence changes only question transport, leaving strict inhibition
fixed. The first 24 studied here were 237–260, followed by 189–236.
All data were used in earlier work.

| Context | Right for launch | Right for current |
|---|---:|---:|
| Broadcast only | 4608 | 7241 |
| Local trace on strict links | 7228 | 4627 |
| Local trace on ordinary links | 7228 | 4627 |
| Local trace to every neighbour | 7163 | 4671 |
| Local trace on reversed links | 4608 | 7241 |

Every row has 7776 opportunities. Without switching each scored
7235. In 237–260 launch scoring improved from 1546 to 2437. On
189–236 it improved from 3062 to 4791. The advantage has the same
sign on 72/72. Only 16 of the 7254 broadcast pairs correct in both
isolated replays were lost to overlap under current scoring. Most
of the launch deficit is about which question is answered. On
same-path repeats two ticks apart the strict trace scored 816/864
for launch vs 421 for all neighbours. Direction matters most in
this comparison where the second wave can inherit the first context.

## Putting the trace inside the Chorus experiment

[Continuous assay](../../pandora/valve_continuous.py) and [counts](../../pandora/results/valves/valve-continuous.json).
Use the exact traffic generator and scorer from 6ab877af. An external
reader learns one delay per site on isolated training walks with known
starts. Its task is to deliver the sign from launch exactly 32 ticks
later. The test stream contains overlapping walks without event markers.
All approaches have the same strict inhibitory contacts. Only the
direction for carrying questions changes. A shared table pools the
three calibration questions. The original control uses separate tables.

On 237–260 the original control reproduced the partner's site counts.
Switch the question on a four-tick schedule independent of launches.
Run all three starting phases. F1 counts exact signed events, with
two times hits divided by two times hits plus misses plus extras.
A wrong sign costs both a miss and an extra. There are 36864 targets
over 299505 ticks per row.

| Question handling | Hits | Misses | Extras | F1 |
|---|---:|---:|---:|---:|
| Unchanged, separate tables | 35897 | 967 | 167 | .98445 |
| Unchanged, shared table | 35897 | 967 | 169 | .98442 |
| Changing broadcast | 20398 | 16466 | 11748 | .59116 |
| Trace on strict links | 35883 | 981 | 179 | .98409 |
| Trace on ordinary links | 35883 | 981 | 179 | .98409 |
| Trace to all neighbours | 34112 | 2752 | 1897 | .93620 |
| Reverse trace only | 20720 | 16144 | 11418 | .60056 |

Of 3459 simultaneous pairs, 3257 had the right sign counts with the
directed trace versus 1151 under broadcast. Same-sign sources remain
indistinguishable. These are counts at required ticks, not proof of
event identity. A volume can use a supplied rule to carry a question
without being told which packet it belongs to. No autonomous choice
between obeying an earlier request and accepting a correction was
tested. Both would be useful. The next comparison should vary the
consequence of switching from finish the pending job to cancel and
replace it, holding local traffic fixed. Require separate measurements
for timing, remembered context and downstream outcome. Include speed
jitter and contradictory contact histories before generalizing.

## Replay

From this checkout, supply a trusted checkout of the linked Chorus
revision 6ab877af or its handoff tip 16f3dd47. The loader checks the
source blob. No installation of the other branches is needed.

    python -m pandora.valve_council --save pairs.json
    python -m pandora.valve_council --trace --save trace.json
    $env:VALVE_CHORUS = (Resolve-Path PATH_TO_CHORUS_CHECKOUT).Path
    python -B -m pandora.valve_continuous --chorus $env:VALVE_CHORUS --save continuous.json
    python -B -m unittest pandora.test_valve_council pandora.test_branch_field pandora.test_branch_relay pandora.test_branch_valves

The isolated restart test blocks model, file and network access apart
from the two source modules. It checkpoints the active local bias and
inhibition before changing the question. The continuous receiver is
an external observer. No body, learned question selection, fresh
lattices or density qualification. [Verification lead](../../debt/pool/2026-12-17-a-local-question-trace-can-change-which.md).

All 15 tests passed with VALVE_CHORUS set to the verified study checkout.
