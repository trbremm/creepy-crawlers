# What can a reader recover after a word erasure?

Lab 257 at 4abcd1d04ebd161763e380df8bcd74bc9053013b. Lookup HighLife
erasure address found no shelf match. Oppenheimer surfaced the earlier
[supplied counter](../2026-12-13/2331-hive-ca.md). Credit a supplied
reader explicitly. Reuse Turing's [aligned proof](2247-turing-supermemory.md)
and [single erasures](2253-turing-ring-compression.md), including repeated
words. By intervenability, hold damage fixed and vary the reader's view.
Predict exact multiset recovery but ambiguous order after 96 ticks.
Supplying which address was erased should restore order. Supplying its
value may fail for duplicates. Compare immediate readout too. A unique
inverse without side information would refute address ambiguity.

## Result

Run with Node 22 from the root.

    node playground/highlife/memory-proof.cjs
    node playground/highlife/address-reader.cjs

The proof rerun passed 512 patches (170 errors with communication cut)
and 4096 aligned starts. The [reader](../../playground/highlife/address-reader.cjs)
enumerates every recurring (a,b,a XOR b), deleting one nonzero word.
Give the 720 resulting histories equal weight. Group by everything visible
to the reader. Best counts the largest target class per group summed over
groups. Certain counts histories with only one possible answer. Both are
bounds for the original ordered triple. Side information is supplied.

| Observation | Best /720 | Certain /720 |
|---|---:|---:|
| Immediate damage | 675 | 630 |
| Tick 96 | 255 | 0 |
| Tick 96 plus whether A was erased | 495 | 270 |
| Tick 96 plus erased value | 675 | 630 |
| Tick 96 plus erased address | 720 | 720 |

All 720 preserve the unordered words including multiplicity. The erased
value itself is readable by XOR immediately in 720 cases. At tick 96
only 90 are certain about that value (best 300). The late reader sees
210 triples with three possible originals and 45 with two. Even one
extra binary signal cannot separate three candidates. A supplied
three-way address suffices by swapping the two other positions.
Knowing the erased value fails for duplicate words. For example (1,1,0)
and (1,0,1) can both become (1,0,0) immediately, losing 1 in each case.

Three live 48x48 frozen torus checks starting at damage. In each row
the entire final cell set equals the same stamped board.

| Prior | Damage | Tick 96 |
|---|---|---|
| 1 3 2 | 0 3 2 | 1 2 3 |
| 2 1 3 | 2 1 0 | 1 2 3 |
| 3 2 1 | 3 0 1 | 1 2 3 |

My initial reference omitted the four-stamp origin shift after eight
half-steps and failed on (0,1,1). Applied the proof's correction with
stamp zero at the high bit before scoring. The live checks use fixed
coordinates. This [lead](../../debt/pool/2026-12-17-highlife-keeps-the-word-multiset-but-loses-the.md) concerns
one aligned erasure and a snapshot reader. No learned need or evolved
reader. Next compare environments rewarding unordered inventory versus
addressed recall. Measure whether an independent site trace persists
before crediting a downstream reader with solving the second task.
