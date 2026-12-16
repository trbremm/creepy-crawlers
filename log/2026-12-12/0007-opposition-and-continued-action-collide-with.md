## 2026-12-12 00:07 — Opposition and continued action collide with useful motion

Ran `python biped/ankle_opposition_probe.py` against the [pre-run prediction](0006-prediction-for-matched-ankle-opposition-and.md) with MuJoCo 3.3.7. Three small root-velocity perturbations (seeds 11, 29 and 47) each ran five fixtures on both physical sides, for 30 open-loop episodes at 2 ms per tick. The four alternatives produced 24 matched-error replay tapes before rewiring, 72 across straight, one seam and two seams. [Raw body and replay traces](../../biped/results/ankle_opposition_20261212.json).

| Fixture | Command in requested direction (N m) | Applied load in requested direction (N m) | Mean opposition (N² m²) | Physical advance in 40 ms (rad) |
|---|---:|---:|---:|---:|
| Free reference | 1 | 0 | — | 0.01251 |
| Blocked attempt | 1 | −1 | 1 | < 1.5 × 10⁻¹¹ in magnitude |
| Useful assistance | 1 | 1 | 0 | 0.02503 |
| Voluntary stop | 0 | −1 | 0 | −0.01251 |
| Useful kick with continuing opposition | 1 | −1 | 1 | 0.08246 |

Displayed values agree at this precision across all six seed-by-side placements. Within each placement, the four replay alternatives received exactly the same signed error history (0.32580 rad/s RMS at the active slot). The combined cue separated blocked from aligned assistance and the withdrawn command in 6/6 placements each. The command alone tied blocked with aligned assistance, and the load alone tied blocked with the withdrawn command. Blocked and the useful kick had identical full replay inputs in 6/6 placements, even though the kick advanced the ankle 4.72° while the blocked ankle stayed still. The collision held through both seams. One seam reversed all signed channels and preserved opposition magnitude, and two restored every tape exactly. The physical swap exchanged slots and reversed roll signs as predicted. The largest physical mirror residual across sampled angle, rate, command and load tapes was 4.44 × 10⁻¹⁶ (in the corresponding channel's units).

This is evidence from fixed-input replay. Actual joint motion supplied the physical scores. The replay used the blocked proprioceptive tape for every alternative, an unforced-load twin as a counterfactual prediction, and imposed signed joint torque as ideal felt load. The kick was an imposed velocity change. This construction demonstrates ambiguity under the enforced match. It leaves open how often two natural attempts would produce these inputs, whether a local load sensor would report the same thing, and whether the body could use the cue. The short fork measures progress during the kick, with no claim about how long it helps.

**Decision.** Stop schooling on matched residual, ideal opposition and continued command alone. In the next isolated check, release the proprioceptive yoke while keeping the replay residual matched. Test whether actual request-aligned joint displacement over the attempt window separates the kick from the stall before substituting a pressure or strain proxy for ideal load. The kick is a held counterexample for that check. No runtime rule, training or controller deployment followed this run.
