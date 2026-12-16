# One cue, different successors

[Prediction](../log/2026-12-16/0000-t1-sequences.md) ? [Reader](../mendel/recall_chain.py) ? [Volume](../volumes/recall_chain.py) ? [Test](../pandora/recall_chain.py) ? [Results](results.json)

Two copies acquired the same four experiences from each rolling window in the earlier harmonic records. They rehearsed A B C D and A C B D once each. The copies then restarted with only resting tissue and learned links. A supplied the sole launch cue. Five steps ran without external input. Letters come from the evaluator alone.

The previous reciprocal self-return was replaced by a plastic connection from the preceding retrieval to the current distributed contact pattern. During rehearsal each row updates from its own residual and the previous activity. At replay a normalized field retrieves the source projection and excites the next step. There is no event list in the loop. The original observer receives rehearsal writes, but the new connection supplies succession. The three inputs are normalized content (2 components), every eighth contact (128), and their outer product (256). Capacity differs, so this is not a size-matched comparison.

| Input | Correct first successor | All three correct | Both orders correct |
|---|---:|---:|---:|
| Content | 17/96 | 1/96 | 0/48 |
| Contacts | 76/96 | 56/96 | 21/48 |
| Joint | 81/96 | 66/96 | 27/48 |

The evaluator picks the nearest directly cued vector among the four candidates, requiring a 1e-12 margin and nonzero response. The stricter paired score requires both orders to succeed. The joint input recovered the correct contact pattern throughout 81/96 sequences, so reading out content still loses distinctions. The 48 windows overlap within three simulated lives.

In [joint.json](joint.json) row 2 (seed 11, second window), A was followed by B C D then C A in one copy and C B D then B D in the other. Among the 27 successful pairs, 25 differed on the first step beyond D. This is a post hoc nearest-vector description. The loop normalizes even weak residuals. No sequence became quiet immediately after D. There is no learned ending or evidence for meaningful new associations beyond D.

No launch or a cut connection yielded zero activity. Swapping the learned connection exchanged the traces exactly. Midpoint restoration and fresh offline replay matched. This was an isolated tissue test without motor commands or live hardware.

    python -m pandora verify frankenbolt-chain
