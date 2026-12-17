# Growing a numeric compiler rule on first use

Baseline 304e0711. The source compiler rejects swarm/sim.py wrap at
BinOp line 11 and volumes/leaky_funnel_probe.py lead_trace at Call
line 31. L38 suggests pinning the operation and its evidence. L224
suggests replaying the previous compiler and player tests as well.
Reuse the static Python reader, bounded hive, Node and existing player.
The physical part shelf has no compiler instruction slot.

Prediction. A finite expression grammar can supply both missing operations
from independent numeric examples. A plain JavaScript remainder should
fail negative coordinates. Test the new rules on held-out signs, small
fractions and unrelated callers, then repeat with the hive disconnected.
Reject a rule if it misses one check, generates executable text outside
the grammar, or silently changes an old adapter.

## Outcome

The local hive picked direct first for modulo and correct first for
np.where. Both guesses missed. Searching the remaining families found
a sign correction and a conditional respectively. Node matched Python
modulo on 6 search and 120 held-out examples and NumPy where on 27
search and 576 held-out examples. A deliberately substituted JavaScript
remainder failed replay. Three more callers compiled with the saved
modulo rule and no hive.

The first live funnel build failed after synthesis. Resetting pole to
zero erased the pulse response before the release measurement. No rule
was written on that failed build. A second schedule now tries a dip
from the default when the unit pulse fails. With majority at 1, dropping
pole from 1 to 0.9 for 18 ticks and restoring it left a difference of
0.849905. The generated transition matched the source over 160 varied
ticks. This is a scalar feedback experiment with a supplied input.

## Reproduce

On a disposable copy with library/compiler/*.json absent, run the two
growth commands with the local hive. With the committed shelf, skip
growth to check the saved products offline.

    python -m pandora compiler swarm/sim.py --entry wrap --grow
    python -m pandora toy volumes/leaky_funnel_probe.py --entry lead_trace --grow --live

    python -m pandora compiler
    python -m pandora compiler mendel/heading.py --entry separation
    python -m pandora compiler frankenbolt-dents/sim.py --entry gap
    python -m pandora compiler pandora/material_law.py --entry gap
    python -m pandora toy volumes/leaky_funnel_probe.py --check
    python -m unittest pandora.test_compiler_genome pandora.test_research_toy pandora.test_toy pandora.test_hive
    python research-toys/check_pages.py
    python docs/tools/site.py check

26 tests passed. All three live pulse pages passed offline browser
checks at 390 and 1280 pixels in light and dark modes. Site check
reported 183 pages with no errors or warnings. The search needs an
existing trusted scalar reference and a matching expression in the
grammar. Finite checks leave other inputs unproven. Array semantics,
arbitrary new APIs and control flow remain outside this result.
