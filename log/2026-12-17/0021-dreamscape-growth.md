# Dreamscape · let their memory grow! · codex:dreamscape

Owner: "Let their memory grow!" Reproducibility prediction before the test.
Lookup twin trace storage had no shelf match. Reuse the three Mendel readers
and live volumes unchanged. Compare the same seed and world schedule with
the old capacity. First two rounds should match. Survival and Turtles must
retain all 539 records after round three, with the next round reproducible
from disk. Also test Resonance, which silently trims history or evicts pending
writes. More retained records alone cannot demonstrate better behaviour.

## Check

From 8b56abd0, run python -m pandora.test_dreamscape. Both tests passed.
With seed 171217 both first rounds matched the unmodified parent boards
including the saved states. A fourth round from a JSON checkpoint reproduced
the same measurements and states in an independent worker.

| Reader | Round 3 pending + history | Round 4 pending + history |
| --- | --- | --- |
| Resonance | 15 + 524 | 16 + 703 |
| Survival | 13 + 526 | 13 + 706 |
| Turtles | 13 + 526 | 16 + 703 |

The original group continued independently. At round 11 its Resonance
had 16 pending, 512 history and zero pending evictions. Counting evictions
alone misses history trimming. Compare pending plus history with total
writes in these uncut runs. The new group starts from birth with the same
seed. No missing history was reconstructed from a truncated checkpoint.

Use the [growing group commands](../../pandora/DREAMSCAPE.md#growing-memory).
This changes the validated storage budget to 131072 per individual, enough
for the timed night, without changing the trace update law. No transfer or
long-run performance conclusion.
