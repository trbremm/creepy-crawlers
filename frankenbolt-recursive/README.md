# One pulse, repeated retrieval

[Prediction](../log/2026-12-16/0000-t1-recursive.md) ? [Volume](../volumes/reciprocal.py) ? [Test](../pandora/reciprocal.py) ? [Results](results.json) ? [Competition](competition.json)

This is a fixed-history tissue experiment on the same 45 overlapping episode pairs from three simulated T1 lives. In each pair two copies received the same two experiences. Each was cued once to recall a different one. Only the resting deformations of source and observer survived transplantation.

A single shared launch uses the existing Fourier key for zero acceleration history and zero action. This gives a nonzero, nonspecific stimulus. The observer's recall face projects back through the shared contact basis, with smooth divisive saturation at scale 1e-6 squared. This contact pattern excites the original source's signed deformation. Each resulting vector drives the next round. No further cue, lookup or target enters the loop. The evaluator clocks eight rounds. The reciprocal connection is designed. The stored deformations remain fixed during these rounds.

A pair passes only if both outputs exceed 1e-12 and each is closer to its own directly cued vector than the other by more than 1e-12. Direction and magnitude both count. Active counts refer to individual copies.

| Round | Active / 90 | Both correct / 45 | Both correct after three intervening writes / 45 |
|---|---:|---:|---:|
| 1 | 86 | 15 | 13 |
| 2 | 84 | 27 | 23 |
| 8 | 77 | 30 | 26 |

Twelve active outputs pointed against their own targets at round eight. The score can improve through amplitude changes alone. The parent test supplied a specific retrieval cue each time, so its score is not directly comparable.

No prior recall, no launch and disconnected return each produced zero active outputs. Cutting the return immediately after round one preserved that round exactly and silenced all later ones. Rotating the source alone preserved the observer's launch vector but left only one pair matching the changed targets at round eight. This is sensitive to alignment.

## Two competing memories

When both items had been recalled in opposite orders, zero of 45 pairs picked their respective most recent item at round eight. A [follow-up](../pandora/reciprocal_competition.py) ignored sign and compared directions after normalizing. In 41/45 pairs both orders aligned more closely with the larger original vector. Exchanging only the amplitudes written to the observer, with source, directions and order fixed, moved both orders toward the newly stronger item in only 9/45 pairs. Observer strength alone is insufficient to explain competition.

All midpoint continuations and fresh replays matched. No hive, hardware or motor commands. The result supports externally initiated recurrent retrieval. It does not show spontaneous initiation, storage of each successive retrieval, or a chain of different memories.

    python -m pandora verify frankenbolt-recursive
    python -m pandora.reciprocal_competition
