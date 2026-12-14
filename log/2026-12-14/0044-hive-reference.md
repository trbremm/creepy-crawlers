# Can the hive learn to detect a changed reference before recombination?

Assignment #125. Prediction before training. The old triple is the three
named replies used to form AB and AC parities in #121. Change means a
different binary reply for the same requested lane. No claim about changes
of identity or which reply is true. Blind and project readers predict a
complement collision with no state. Hold the packet, lane and new bit
fixed while complementing the old triple. Exactly one changed. Require
24/48 for the untagged ceiling, and 48/48 for each frozen tagged detector
on the complete intervention table. A tag must split all four pairs.

The manager coordinates. After objections compare matched training with
stored A, always stable and the in-sample untagged majority ceiling.
Train only on uniform interventions with starts 11, 29, 47. No teacher
or old triple at detection. Reverse only line order on #121 and six new
groups under the same frozen Smol reader. Score natural changes separately
from balanced interventions. A single miss or false alarm rejects exact
detection. Block flagged combinations before decoding. Compare coverage,
consistency and truth against always combining and binary rollback.
Keep source swaps of equal value as a negative control. Treasurer advises
one bounded local collection, three starts, then stop at replay.

## One bit learned three ways

[Example and replay](../../transformer_shelf/README.md#detect-a-changed-reference-before-decoding)
and [frozen measurements](../../transformer_shelf/reference125/report.json).

The old triples 100 and 011 both send 11. A later A=0 is a change for
100 and agreement for 011. On all eight triples, three named lanes and
two new bit values, every untagged observation occurs with both labels.
The maximum is 24/48 and the mutual information with change is zero.
An extra bit that separates each complement pair suffices. Together
the three transmitted bits now identify the entire original triple.
There is no compression advantage over retaining it.

[School](../../transformer_shelf/reference.py). The sender sees only the
three old binary replies. The receiver gets two parities from the frozen
branch 11 packet, a hard tag, the supplied lane and the new bit. A
12-unit tanh sender and a 48-unit tanh receiver train jointly for 600
Adam steps at .035 with expected binary cross entropy over both possible
tags. No gradient through a sampled message is required. At runtime the
sender thresholds its probability at .5 and the receiver thresholds its
logit at zero. No teacher, truth, model margin or prompt reaches the
receiver. The guard filters rows before the first decoder call. Replace
the tag whenever a new packet is written. There is no persistent history
across packets. The guard and the decision to withhold are supplied.
No weights inside Smol changed.

| Start | Tag in order 000 through 111 | Balanced hits |
|---|---|---:|
| 11 | 10001110 | 48/48 |
| 29 | 00001111 (A) | 48/48 |
| 47 | 11001100 (inverted B) | 48/48 |

All three starts split every complement pair. Inverting just the tag
reversed all 48 decisions per start. Matched receivers trained with A
also scored 48/48 each. A constant tag gave 24/48 each. The balanced
table is the training domain, exhaustively verified after freezing.
The new language prompts test the upstream source distribution.
They introduce no new binary states.

## Frozen SmolLM2-135M replay

For each name triple use six permutations and eight binary assignments.
The original named replies form the packet. Reverse the line order,
holding name bindings and values fixed. Check each of A, B and C as
a separate possible reread before combining. Each check produces up to
three reconstructed values. Examples reuse the same masked attention
and digit probes. They are dependent. New collection used 108 masked
cues and 144 score prompts on six name groups in
[reference_collect.py](../../agent_shelf/information/reference_collect.py).

| Source | Changes / checks | Always stable hits | Untagged in-sample ceiling | Tagged hits per start |
|---|---:|---:|---:|---:|
| Earlier turn archive | 24/1152 | 1128 | 1128 | 1152 |
| #121 transfer | 152/576 | 424 | 536 | 576 |
| New names | 224/864 | 640 | 764 | 864 |

Every learned and stored-A receiver had zero misses and false alarms.
The untagged ceiling chooses the majority label for each visible tuple
on these same rows. The new distribution carried 0.425 bit about change
without the tag and 0.826 with it, equal to the full change entropy.
No claim of a universal 50% limit on biased data.

On the new rows, accepting everything inverted 672 of 2592 bits relative
to the old replies. The guard admitted 640/864 triples (74.1%), all
consistent, with 1498/1920 bits factually right. The 422 accepted errors
were already present. A separate handwritten intervention inverted the
new bit on alarm and decoded every row. It restored the old replies
exactly, scoring 1908/2592 against truth versus 1760/2592 unguarded.
This assumes a binary lane and a preference for the old snapshot.
Substituting B while claiming it was A went undetected on all four
equal-valued worlds. A silent identity change remains unresolved.

## Decision and replay

Keep the learned monitor as an example of a communication code. For
this exact interface storing A is just as effective. Both advisers
endorsed the bounded value-change claim. The Treasurer advised stopping
on a tie. The unexpected variety of encodings survived a tag inversion
control. Next question for the hive is whether it can identify a stale
source when two consistent snapshots disagree about the facts.

From the root run python -m transformer_shelf.reference_replay and
python -m unittest transformer_shelf.test_reference transformer_shelf.test_channel.
All eight tests passed. To retrain separately run python -m
transformer_shelf.reference NEW_DIRECTORY and use Monitor.load with
that root. To recollect, use the local dish interpreter on
agent_shelf/information/reference_collect.py with a new directory and
point the replay there. No live agent loop or free-text verification.
About four minutes elapsed, nine small CPU fits, one local collection
(~20 seconds including startup), two advisers and one Treasurer. No
comparable measured token baseline. No treasury credit.
