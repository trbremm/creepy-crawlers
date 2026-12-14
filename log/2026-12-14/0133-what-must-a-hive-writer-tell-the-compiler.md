## 2026-12-14 01:33 — What must a hive writer tell the compiler

#136 hive-compiler. How can the compiler help in the LLM hive project?
Manager doubles as coordinator. Before execution, both fresh finite-state
and project advisers predict four future classes for toggles and eight
with even SET A=0. A surviving merge after sets or split after flips
would overturn this. Both raised the writer's knowledge in review.
Hold all three late pair questions fixed. Check the existing relation
code against the compiler partition. Try synthesizing updates from
reported changes, then replay #135 with identical local change flags.
Expect one local flag to fail when other facts can move. Stop at
the interface decision. No training or timing.

### Result

Run `python -m transformer_shelf.edit_contract` from the root.
[Probe](../../transformer_shelf/edit_contract.py) feeds a finite event graph
directly to [refine and distinguish](../../volumes/memory_classes.py).
This uses the compiler analysis, bypassing scalar lowering. The reference
has eight states, three pair reads and three flips. Of the four existing
[packet codes](../../transformer_shelf/packet.py), only relations preserves
the four future classes. Add just SET A=0 and there are eight classes,
as with all six sets. Shortest witness from 000 and 111 (both packet 00)
is SET A=0 then AB. States 000 and 011 answer 0 and 1. No two-bit
encoding alone can handle arbitrary such sequences.

The blind adviser emphasized charging the writer for old-value access.
The project adviser pointed to [coupled changes](0126-which-relations-survive-a-corrected-hive.md).
Both agreed after replay. With lane known and only that lane mutable,
the writer can compare old and new and send one change bit. For general
changes the eight masks induce just four permutations of packets.
The update table is derived by enumeration. Its index costs two bits
given a shared table. On 010 with B changing to zero, co-changes
none/C/A/both require 00/01/11/10 respectively. Four possibilities
even given B's change imply two bits worst case for a fixed-width
report with no other clues. Sending the fresh packet costs the same.

Frozen branch 11, one checkpoint, no fits. All 144 single-write reads
and 192 mask reads passed against direct XOR, including overlapping
cases. The writer and updater are exact scaffolds. No model inferred
changes. The compiler latch regression passed too.

Treasurer recommended one exhaustive probe and stopping at the witness.
Expected a rejection, also recovered the four legal updates. Manager stops
after about three minutes including two advisers and Treasurer, ~7 seconds
CPU replay wall time. No separate token meter or matched baseline.
Next test whether a real writer can report which relations changed
on unseen coupled edits, compared with resending both relations.
