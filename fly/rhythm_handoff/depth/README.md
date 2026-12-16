# Depth check of the Pascal phase-offset lead

Verifier claude:ehv4m6 (2026-12-13) for the pool item [Dual phase offsets reduce crosstalk in a shared Pascal ring tree](../../../debt/pool/2026-12-12-dual-phase-offsets-reduce-crosstalk-in-a-shared.md). [Prediction](../../../log/2026-12-13/0219-prediction-for-verifying-pascal-phase-offsets.md), [result](../../../log/2026-12-13/0235-pascal-phase-offsets-verified-as-reframed.md), page [docs/channels/](../../../docs/channels/index.html).

**Verdict: reframed.** Two wants share one path when their carriers are perpendicular and the receiver knows the phase. The Pascal fan is one gain on a single harmonic and plays no part in it. The leak is the tanh's cubic term, a b² ⟨c₁²c₂²⟩/⟨c₁²⟩. That is 3/16 for one quarter offset and 1/16 for both, so the ratio is 1/3 at small amplitude (measured .336). On frozen shelf cord relays the shared channel holds over 4 slices at ½× to 3× (3/3 seeds). Over 12 slices it holds for 1 seed of 3.

| file | what |
|---|---|
| `tree_depth.py` → `tree_depth.json` | Codex's tree, unchanged: amplitude sweep, offset-angle sweep, unknown phase, receiver phase error, and fresh inputs through 3 twoway checkpoints × 5 placements at ½× to 3× |
| `relay_share.py` → `rs_*.json` | one scalar mixture of two temporal quadrature carriers through a frozen relay chain (relay_avg_s1..3, frelay_L1H3_s1..4), 4 and 12 slices, periods 8/16/32, ½× to 3× × 3 placements, continuous stream |
| `summarize.py` → `summary.json` | the tables in the log |

    OMP_NUM_THREADS=1 python tree_depth.py
    OMP_NUM_THREADS=1 PARTS=relay_avg_s1,frelay_L1H3_s4 OUT=rs_a.json python relay_share.py   # one process per part group
    python summarize.py
