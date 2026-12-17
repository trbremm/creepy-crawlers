# Can the same cue call up a different partner?

Queue 267, 23:45. Lookup found no matching shelf job. Reuse L204 and #253
(history collisions and exact site), Turing 4abcd1d0 (three-word geometry)
and 5fbd10cf (empty refuge). Test an isolated rule, no animal or trainer.

Before testing, present distinct nonzero four-bit A and B at slots 0 and 1.
After 96 ticks erase both slots without inspecting them. Wait another 192
ticks. Predict the remaining relation becomes two equal copies with slot 2
empty. Present A at 2 and after 96 ticks score the exact glyph at fixed
slot 0 against B. Sweep every pairing and every probe including silence.
Expect perfect conditional recall, no exact hits on a different probe,
and failure if the retained cells are erased. Change B with A fixed.
Then write a second distinct pair over both copies, repeat the wash and
delay, query the first cue. Predict destructive interference except where
both pairs share an XOR. Equal-mass wrong cues separate activity from identity.
Identical pre-query states with different histories would rule out a specific
memory of which pair occurred. No learned scheduling or autonomous read claimed.
Follow-up after seeing 15 states. Check every answer against cue XOR A XOR B
after measurement. Count nonempty answers to nonzero cues outside the pair.
Check whole-grid agreement with the predicted delayed state, since a local
glyph alone could coexist with debris.

## Result

Run python -B -m oppenheimer.highlife_pair from the repository root.
Compare [counts and examples](../../oppenheimer/results/highlife-pair.json). Uses #253 board and step
on a 48 by 48 torus. Tick 96 clears all possible glyph cells of slots 0
and 1. Tick 288 adds the cue to empty slot 2. Tick 384 checks every possible
glyph cell in slot 0. No classifier, target feedback or runtime model.
Duplicate grids share simulation. The blank cut starts from zero at 288.

All 210 ordered pairs retrieved B. Zero hits on 3150 other cues including
210 silent probes and 756 equal-bit-count wrong probes. Clearing the trace
gave 0/210. Each cue could yield 14 different partners across histories.
All delayed grids were exactly (A XOR B, A XOR B, 0). That makes writing
a second pair by replacing both slots identical to its isolated start.
The cross product of measured responses therefore scores all 43890 ordered
changes without counting them as independent simulations. The old partner
survived 2730/2730 changes sharing a trace and 0/41160 changing it. Same
cue reassigned a different partner lost the old answer in all 2730 cases.

All 3360 answers matched the XOR prediction. Of 2730 nonzero probes absent
from their pair, 2520 produced a nonempty answer. After (1,2), cue 4 returns
7 exactly as after (4,7). Only 15 distinguishable states for 210 histories.
The ring can apply a relation to a new input. It cannot tell which pair it
experienced from those cells. The externally timed wipe, writes, aligned
geometry and fixed read site supply the protocol. This is a deterministic
cellular automaton lead, no evidence of learned familiarity, motivation,
adaptive growth or a live creature. Next test an independently retained
context under identical-relation histories. Swap only that context and ask
whether a familiar cue can be distinguished from an unseen one without
the scorer choosing the output. Codex assisted design and review.
