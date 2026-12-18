# Can Ouroboros digest a dialogue into restartable memory?

At fbcb31f1. Synthetic only. Treat context as old instructions whose
effects a later question can still distinguish. Predict truncating to
the newest turn loses an unmentioned object. If a rebuilt memory can
retain it, ask about its previous value to challenge the compression.
Reuse Ouroboros MAP's split learner, direct and cut comparisons and
the recursive hive's occurrence overrides for two eyes of one shield.
No real transcripts, model calls or live brain.

## Replay

Run `node ouroboros/context.mjs` with Node 22.17. Lookup L191 cautions
that state codes change cost. L194 asks when extra questions pay. The
Oppenheimer Librarian ordering brief concerns search order, not a reader
of overwritten facts. Keep the existing split comparison and report costs.
No Pandora supplier for natural language compression was used.

Both shield eyes start at zero. Each synthetic turn supplies three bits,
which eye to write, its new binary position, and which eye to read.
The teacher edits one occurrence and expands the recursive hive. Only
the last tick of a turn reports a position. Ouroboros may reset and
ask arbitrary prefixes. The longest training probe was 11 bits. Test
all 4096 twelve-bit inputs, including repeated overwrites, without updates.

| Split and initial depth | Probes | States | Final correct | Entire trace correct |
| --- | ---: | ---: | ---: | ---: |
| rebuilt 1 |34|5|2394|584|
| rebuilt 2 |54|6|3200|2488|
| rebuilt 3 |126|7|3200|2488|
| rebuilt 4 |372|12|4096|4096|
| direct 4 |372|12|4096|4096|
| cut 4 |126|1|2176|880|

Depth five hit the learner's probe budget. At depth four, serialize
four logical registers after three turns, restore in memory, then feed
only the fourth turn. Four distinct boundary codes suffice. The circuit
itself costs 887 JSON bytes, shared across trials. Direct inequality
ties. A supplied pair of binary registers would need only two state bits
at turn boundaries. No evidence of storage savings on short text.

Swapping just the final read address drops the rebuilt circuit to 2048.
Replaying only the fourth turn from blank gives 3200. I initially
expected the same ceiling for keeping four previous input bits. Wrong.
Those include the third edit too. Even giving every such tail plus the
fourth turn its test-set majority answer yields 3712. This oracle
bound is for raw input tails without earlier replies.

## A question the state cannot answer

000 000 and 010 000 first put the east eye at zero or one and read
it, then set it to zero and read again. They end with identical registers
but opposite first answers. A reader of this state alone cannot recover
the old value. Preserve source access separately if retrospective questions
matter. No private data, LLM, tokenizer, natural language extraction,
physical restart or live volume tested. Next withhold a correction question
and compare a revision pointer with another equally sized raw tail.
