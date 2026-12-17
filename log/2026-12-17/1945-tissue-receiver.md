# Does a tissue value reach the fish head?

Refs #444. Lab 220, base c1da37ff5e92fb0e43663fd47522d0f878086cde.
Lookup for tissue joint rider found L190 and the existing fish lead.
Oppenheimer returned the [pond study](../2026-12-14/0331-results-the-joint-between-the-hive-s-bud-genome.md).
Reuse its gain settings and joint.board. Separate recovery by the translator
from actual transmission to the head, as a test of intervenability.
Fix name and source so metadata cannot identify a genome.

At fixed intent 01, I predict 16 rider values will round-trip but give one executable board and one response. A diagnostic adapter mapping fire.gain to the existing 0.84/1.16 eye scales should split food-head traces. Swapping the two readings should swap responses. Any native difference refutes the first claim. Identical connected traces would challenge the input or readout. Compare all single-bit edges and record bends separately.

## Result

Run `python -m joint.tissue_receiver` from the repository root.
[Diagnostic](../../joint/tissue_receiver.py) and [verification lead](../../debt/pool/2026-12-17-eye-gain-changes-compiled-fish-bends-despite.md).
Fixed-input replay on the held fish_twowant2 board. Each row covers
all 16 tissue strings after 01 (approach food, avoid hunter).
Counts below are distinct values. Compile each byte-identical descriptor
once across all arms (three builds). Reset between food blobs at +3 and
-3, hunter dark, 12 ticks each with the standard host.

| Route | Cards | Recovered codes | Descriptors | Built boards | Food steers | Bend traces |
|---|---:|---:|---:|---:|---:|---:|
| Plain | 1 | 1 | 1 | 1 | 1 | 1 |
| Rider | 16 | 16 | 1 | 1 | 1 | 1 |
| Read gain | 16 | 16 | 2 | 2 | 2 | 2 |
| Swap mapping | 16 | 16 | 2 | 2 | 2 | 2 |

Plain translation puts tissue in residue. With numbers.rider the reverse
translator recovers every bit. All 32 one-bit comparisons then collapse
at joint.board.compose, before artifacts.build. No receiver can recover
the setting from that descriptor alone.

The diagnostic maps fire.gain 3.88 and 5.32 to eye gains 0.84 and 1.16
on both organs. This supplied scaling is a sensitivity control, with no
claim of equivalent biology. All eight gain edges change the board, food
steer and bends. Stride, copy distance and docking reach change none of
their eight edges each. Swapping the mapping exchanges the two boards
exactly. These are repeated assignments of two responses, not eight
independent trials.

| Scale | Food steer +3 at tick 12 | Food steer -3 at tick 12 |
|---|---:|---:|
| 0.84 | 1.029338 | -1.053039 |
| 1 | 1.029826 | -1.053231 |
| 1.16 | 1.030346 | -1.053547 |

Low versus high first differs at tick 2 for the head and tick 4 for
the bends (one-based). Exact differences occur in 22/24 head samples
(maximum 0.114041) and 126/288 joint samples (maximum 0.040123).
Equal survival in the prior ponds cannot establish equal transmission.
No pond rerun, new registry fields or native tissue reader. Next isolate
a food-only reader with a hunter-only stimulus as a leakage control.
