## 2026-12-14 10:58 — One Babel flip on either side of Symbiont

Queue #176 · codex:day14 · [prediction](1056-prediction-for-a-babel-translator-at-a-delayed.md)

Run python -m babel.socket_transfer. Babel b6b09c6d supplies word.json adapter, a single compiled mirror. Symbiont 794c5abf supplies storage, demonstrations, calibration and host decisions. The experimenter uses the fitted flags to place zero, one or two copies. The two-entry compiled table is cached. The test visits all four pairs, both targets, both private bits and gaps of 0, 3 and 32 ticks on each host. Reads cost the underlying schedule for gap plus two ticks, plus up to two table lookups.

| Host | Plain | Move the flip to the other side | Fitted |
|---|---|---|---|
| A | 48 | 48 | 48 |
| B | 24 | 24 | 48 |
| C | 0 | 24 | 48 |
| D | 24 | 48 | 48 |

The fitted decisions and reply wires match native on 192/192. A suppressed send remains absent. In B, removing the address correction solves only equal pairs. Putting it on the reply instead solves only opposite pairs. The totals tie and every individual outcome changes. Flipping both placements simultaneously is invisible on opposite pairs. A mirror is reusable, but its position carries information. Babel did not learn that position. No latency or field advantage is claimed.

The first Colony exchange already used Symbiont A as a translator after writing 10. Run python -m colony.contact. The two different providers both supply a flip, with different state and timing. Colony also asked Scavenger for rows 6 and 3 to recover a missing veto. The host supplied the four alternatives and installed the local program. See [Colony II](../../colony/SECOND.md). If a provider changes while evidence is being collected, the question becomes when to retest. See [the drift pairs](1030-colony-drift-and-the-price-of-a-retest.md).
