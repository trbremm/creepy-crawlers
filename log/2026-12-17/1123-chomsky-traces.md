# Chomsky reads the grown trace language

Baselines cff65685 and specialist cb4ea024. Owner asked for collaboration.
Lookup Chomsky grammar trace found no direct match. Reuse the specialist
custom grammar school and offline examiner, the 918-program interpreter,
and L45's unused combinations. Keep the two branches separate.

Prediction. One join token class can fit the pupil if its source lexeme
is retained. Erase that index and prepend and append should collide
syntactically while differing on two rows. Compare every skeleton, tree
and reconstructed program, incomplete inputs, canonical ordering and
actual execution. Count syntactic success separately from semantics.

## Outcome

I contacted the specialist thread and shared the grammar constraints,
exam counts and a two-row counterexample. The specialist confirmed
the category and lexeme split and suggested retaining this regression.
No files in the specialist checkout changed. The new bench is opt-in.

I ran the bench against two snapshots of codex/cajal-school-1217.
The first, cb4ea024cdff4f97bd8fa44d40340f05938a1968, supplies the
parser. The second, 35000a9ad90b842c39753f915fc5d61ad7994b82, adds the
language architecture school. Both returned the same report. An initial
partial archive lacked the volume and founder data needed to grow the
pupil. Use a full checkout for reproduction.

The supplied grammar has 29 states, 15 token kinds including the end
marker, 16 productions and no SLR conflicts. Each run taught fresh
pupils for seeds 11, 29 and 47. For each seed all 918 valid programs
matched the formal trees. There were 306 distinct grammatical inputs,
each repeated with three different join payloads. The 102 distinct
truncated forms matched the formal rejection positions. Two more forms
with reversed or repeated conditions parsed successfully, then failed
the decoder's canonical order check.

The learned component chose shift, reduce, accept and reject. The
school supplied the grammar, local lessons, scanner and stack.
The trace branch supplied the token payloads and checked decoder.
All 918 programs reconstructed exactly for each seed and produced
the original output for [(0,7),(1,3)] at strength 2. That execution
check covers one input. It does not show semantic learning or general
equivalence. The parser sees neither the join payload nor the answer.
A missing or invalid join value stops decoding. For keep first join
once copy the same tree yields A, A A B or A B A. A compressor that
retains only the token kinds loses the distinction. The earlier
architecture school's stale binding result is another reason to check
meaning after syntax. This bench does not evaluate that school's codec.

## Reproduce

Use Python and Node 22.17 or later in the pipeline checkout. Point
CHOMSKY_SCHOOL to a trusted checkout of either specialist commit.
The test skips the three-seed exam only if no path is specified and
the local checkout lacks the school. Setting a bad path fails.

    $env:CHOMSKY_SCHOOL = (Resolve-Path ../cc-cajal16).Path
    python -m library.methods.chomsky_trace --school $env:CHOMSKY_SCHOOL
    python -m unittest pandora.test_chomsky_trace pandora.test_substrate_genome pandora.test_interpreter_genome

All 13 targeted tests passed at 35000a9a with the school enabled.
The old and new specialist snapshots ran the same three-seed bench.
