# What can the hive compute after the question changes?

Assignment #121. Before replay, compare two-bit messages for three uniform
bits. A late query asks A, B, C, AB, AC or BC (pairs mean XOR). Uniform
queries, no receiver access to prompts, names, confidence or hidden state.
Blind adviser predicts two shared-anchor parities preserve all relations,
lose all individual values and need one extra read for singles. Project
adviser suggests raw AB may cost less. After exchange test every partition
into at most four messages. A lossless policy below 24 reads per 48 cases
refutes the predicted half. Also test query mixtures and a global complement.

On saved Smol turns expect actual errors to break the tie. One fixed
anchor may propagate a bad value more often than asking directly for
the requested bit. Compare both with the same read count, scoring against
reader outputs and separately against truth. Keep the known leaf failure
separate. If recoverable signals go unused, test a new set of shared-name
triples (seed/seed_tip/root_tip, note/note_id/page_id, key/key_tag/box_tag,
ink/ink_pad/pen_pad) with the same frozen reader. Change only order at
reread to test correlated errors. Stop at the bounded computation.

First exact result. 216 partitions score 38/48 unassisted. None allow
perfect recovery with one read. Keep first canonical 5+5 error partition,
first feasible 12+12 balanced partition, raw AB and anchored AB,AC parities.
Break all ties toward zero and first legal address, except fixed anchor A
for parities and C for raw. Compare query-directed single reads for parity,
then reverse line order at reread only. Keep the same input prompts for
all encoders, even though raw storage could skip collecting C. No fitting.
Treasurer approved one 168-prompt frozen transfer check, then stop.

## The cost of keeping a question open

[Replay and editable example](../../transformer_shelf/README.md#two-bits-before-the-question)
and [complete report](../../transformer_shelf/hive121.json). The manager
coordinated. The fresh reader knew only the channel problem. The project
reader identified the existing dialogue interface. Both reviewed the result.

The [enumerator](../../transformer_shelf/channel.py) visits 2,795 partitions
of eight worlds into at most four nonempty groups, ignoring wire renamings.
One deterministic sender, no knowledge of the late question, independent
uniform worlds and questions. For each group and question, count the minority
as errors without a read. If both answers occur, every member needs a read.
A single lane can settle that group exactly iff its column is the answer
column or its complement. The lane may depend on the query and message only.
This excludes sender-selected addresses, arbitrary computed replies and
extra information in timing. A fixed address must work across all groups.

* 216 codes attain the unaided maximum 38/48. None can recover exactly
  with one extra lane read. The best recoverable codes score 36/48 unaided.
  In the first immediate group 000, 001 and 010 share a message. BC needs
  0, 1, 1. No input lane splits those worlds that way.
* 284 partitions admit exact recovery and 61 allow one fixed address.
  Minimum 24 reads, reached by 24 partitions. Raw AB needs C for C, AC
  and BC. The relations code needs A for each single and nothing for
  pairs. Both cost half a read. One balanced code gives 0.5 bit about
  every query and needs 12 single and 12 pair reads. That split requires
  variable addressing for a single deterministic code. Time sharing
  between raw and relations could also balance average traffic.
* Charge two initial bits per world, then one response bit per read.
  A fixed lane needs no address payload. Balanced and direct use two
  explicit address bits per request if the source lacks the query and
  packet. Request signalling and the question itself are separate.
  These are communication counts. The replay collected all three source
  replies once even for raw, which could skip C initially. A repeated
  reply is a cached value, with no second model execution required.

## What survives a real reader

Frozen local SmolLM2-135M. The existing turn reader selects a line using
nine attention heads, rotates that line into the middle, intervenes on
the neighbours and decodes two logit readings with its frozen tree.
[Dialogue cases](../../agent_shelf/information/dialogue.py) maintain the
identity of A,B,C through all six line permutations. The sender and
receiver use constructed binary trees executed by the frozen transformer
branch 11. No trained communication protocol. The same-order receiver
recovered every requested function of the replies. Scores below compare
with the underlying facts. Same-order accuracy tied, contrary to the
prediction of differential error propagation. The same wrong anchor
cancels when reused to recover the other two values.

| Sample | Raw unaided | Relations unaided | Balanced unaided | Immediate unaided | Same-order recovery |
|---|---:|---:|---:|---:|---:|
| Archived 384 worlds x 6 | 1704 | 1704 | 1704 | 1794 | 2268/2304 |
| New 192 worlds x 6 | 644 | 644 | 646 | 670 | 784/1152 |

The blind spot is visible in the new relations packet. H(M) = 1.98168
bits. I(M with the true triple) = 0.66643 bit. H(M given that triple)
= 1.31525 bits as the names and line order vary. These are exact pooled
frequencies on this design. Neither context nor logits reach the decoder.
The post-hoc best decoder on this table could recover 740/1152 unaided
versus the frozen 644. That ceiling has seen the answers.

Reverse only the order at reread. Hold identities, values and initial
wire fixed. Each column uses 144 reads per triple across 288 queries.

| New names | Same | Raw fixed C | Relations fixed A | Balanced | Relations direct |
|---|---:|---:|---:|---:|---:|
| seed / seed_tip / root_tip | 252 | 252 | 204 | 240 | 252 |
| note / note_id / page_id | 156 | 156 | 156 | 144 | 156 |
| key / key_tag / box_tag | 192 | 192 | 192 | 192 | 192 |
| ink / ink_pad / pen_pad | 184 | 184 | 176 | 180 | 184 |

The new fixed A read repaired 20 and spoiled 76 decisions. Direct repaired
and spoiled 76 each. Its unchanged total follows from pairing each order
with its reverse for singles. On the archive fixed A fell to 2220/2304,
direct stayed at 2268. For seed=1, root_tip=0, seed_tip=0 in that order,
the initial named replies are 100, packet 11. Reverse the lines and seed
returns 0. Reconstructing from that anchor gives 011. All relationships
survive. Every absolute answer flips. Of 148 wrong initial reads across
576 new probes, 136 targeted the right line. Ask next whether the reader
can detect a changed reference before recombining replies.

## Reproduction and decision

Run python -m unittest transformer_shelf.test_channel and python -m
transformer_shelf.hive from the root. Four channel tests and three
existing turn tests passed. To recollect the 168 new prompts use the
local dish interpreter with agent_shelf/information/channel_collect.py
and a new directory, then point the replay at that directory. The saved
channel121/fresh.npz holds 72 masked cues and 96 score prompts. Multiple
questions and worlds reuse them. One checkpoint, deliberately similar
names, no independent model starts or free-generation claim.

The Treasurer recommended a bounded replay, then allowed one local
transfer batch after the ideal ranking split. Keep that separate check
because the order intervention exposed the anchor failure. Stop without
retuning. About six minutes elapsed, two advisers, one Treasurer, one
local collection (~19 seconds including startup). No comparative token
credit. Workflow costs remain uncleared in all three categories.
