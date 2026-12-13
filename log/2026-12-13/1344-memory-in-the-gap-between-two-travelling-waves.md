## 2026-12-13 13:44 — Memory in the gap between two travelling waves


#42 relational-wave-memory. Can a memory live in the gap between two travelling waves even when neither alone gives the answer? The ring experiment [#40](1334-space-through-a-single-wire-and-back.md) lost absolute position while preserving neighbours. PARTS.md phase code motivates a shared carrier. Reuse the two displaced reflections in #40 for motion. Isolated classical geometry, no training.

Prediction before running. Write an eight-way symbol m as a phase gap between two triangular waves on eight cells. Choose the first phase uniformly, independent of m. For comparison write m directly as the starting phase of an absolute wave. All move one cell each tick. Apply a single kick on tick 4 and read only the fields at tick 8. Enumerate all m and first phases. Shared uniform kicks should leave all eight gaps recoverable by circular correlation. Each individual trajectory should remain equally compatible with all eight m. Absolute phase should score 1/8 after a uniform kick even with the clock. A mismatch on shared kicks or single-wave leakage would challenge the account.

Rival: the pair merely offers redundancy and should also rescue independent kicks of equal marginal size. Expect instead that independent uniform kicks erase the original symbol at readout. A one-cell slip on B should fool the fixed reader but be correctable if known. Curiosity control: opposite kicks k and −k give relative change −2k, so parity should survive on this even ring although the exact guess drops to 1/4. Stop after these matched comparisons.

## Result

[Probe](../../volumes/relational_wave_memory.py) · [Raw counts and shared kick](../../volumes/results/relational_wave_memory.txt) · [Opposite](../../volumes/results/relational_wave_opposite_42.txt) · [Slip](../../volumes/results/relational_wave_slip_42.txt)

Run `python volumes/relational_wave_memory.py --audit`. Try `--kick 2 -2` and `--kick 2 3`. Exact enumeration, Python 3, no randomness. At each read the decoder rotates A until its dot product with B peaks. The absolute comparator uses the original template instead of A and subtracts elapsed ticks. Each condition contains 8 symbols × 8 origins × the indicated set of kicks. Absolute trials repeat across origins. Counts are exhaustive cases, not independent samples.

| Kick at tick 4 | Cases | Gap exact | Gap parity | Absolute exact | Best possible pair at tick 8 |
|---|---:|---:|---:|---:|---:|
| None | 64 | 64 | 64 | 64 | 64 |
| Shared k | 512 | 512 | 512 | 64 | 512 |
| B gets k+1 | 512 | 0 | 0 | 64 | 512 |
| Opposite k and −k | 512 | 128 | 512 | 64 | 128 |
| Independent | 4096 | 512 | 2048 | 512 | 512 |

All predictions held. To bound any deterministic reader, group identical observations and count the most frequent symbol in each group. Even with its entire nine-frame history, each wave on its own gave eight equally frequent symbols per observation, so any single-wave guess scores 1/8. This relies on a uniform unknown origin. A reader with both histories could read before the kick. Pair scores above use only the last frame.

Watch tick 4. With +2 on both rings, the absolute reader changes 3 to 5 while the gap stays 3. With +2 and −2, the gap jumps from 3 to 7, preserving oddness. The inferred gap is m plus the difference of kicks modulo eight. Opposite shifts change that by an even number. A fixed extra step on B breaks every uncorrected read but subtracting one restores every symbol. Independent shifts leave all symbols equally plausible even given the full final pair.

Decision: keep phase difference as a classical example of protection against shared motion only. This costs a second field and a whole-ring correlation read. Ideal permutations provide transport. No learning, quantum state or energy claim. Next question: can a local coincidence sensor recover the parity bit without scanning every rotation?
