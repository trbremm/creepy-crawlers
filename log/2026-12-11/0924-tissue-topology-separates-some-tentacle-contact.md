## 2026-12-11 09:24 — Tissue topology separates some tentacle contact traces but not all


[Fixed protocol](0922-pre-run-topology-of-tissue-on-the-spatial.md). Used `node walk/tentacle_toy/multi/spatial_probe.mjs all buffered observe` to capture [body inputs](../../walk/results/tentacle_tissue_inputs_20261211T082327913Z_11-29-47.json.gz). Used `OPENBLAS_NUM_THREADS=1 /workspace/work/motor-venv/bin/python volumes/tentacle_tissue_probe.py walk/results/tentacle_tissue_inputs_20261211T082327913Z_11-29-47.json.gz` for the [raw interventions and graph fixtures](../../volumes/results/tentacle_tissue_20261211T082408962470Z.json.gz). There were 3,600 recorded frames from the existing 3-D worlds. Self-contact force appeared on 131, 176 and 131 frames (seeds 11, 29 and 47); between-arm force on 84, 254 and 84; object contact force on 786, 821 and 883. The observation hook does not feed into the motor loop. The labels were used to remove one real input for analysis. The tissue itself saw combined force, bending and actuator drive.

We found 13 self/object windows (4, 3, 6 across seeds) and 8 inter-arm/object windows (1, 5, 2). We retained the shortages. Each window was replayed at three scales and through three graphs, giving 189 topology/world/window cases, each with four matched branches. At 64 sites:

| Contact pair | Graph | Source-arm retention | Shared response overlap | Response energy | Cross-response near corresponding axial level |
| --- | --- | ---: | ---: | ---: | ---: |
| Self/object | Continuous | 34.7% | 0.440 | 19.17 | 35.1% |
| Self/object | Seams | 53.0% | 0.326 | 20.65 | 36.4% |
| Self/object | Rewired seams | 51.3% | 0.364 | 19.13 | 11.9% |
| Inter-arm/object | Continuous | 34.0% | 0.179 | 24.60 | 58.2% |
| Inter-arm/object | Seams | 48.1% | 0.227 | 23.08 | 47.1% |
| Inter-arm/object | Rewired seams | 48.1% | 0.351 | 23.64 | 21.4% |

Values are medians over windows, with response energy in the probe's normalized units. Retention and separation passed the pre-logged paired bar in two of three seeds for self/object, with no seed losing 25% of energy on the paired median. For inter-arm/object, retention rose but overlap also increased in all three seeds. In-arm links replaced cross-arm links in the insulation intervention. Total edge count, per-site weighted degrees and the longitudinal backbone were held fixed. Only endpoints changed in local-seam versus rewired comparisons. Rewiring sent less of the cross-response to the original axial neighborhood in all three finest-resolution seeds for both contrasts.

At 16 sites, local seams reduced overlap for both contact contrasts in all three seeds. At 32 sites the directions were mixed. This changes the resolution on the same body, with the number of longitudinal levels and cross-seam positions tied to the patch subdivision. It is not a scaling law for larger bodies. The matched graphs shared a linearized spectral radius of 0.97123, and no response was still above its relative 5% threshold at the end of the observation window. At the finest resolution median persistence after removal was 13.5–15 ticks across groups (0.27–0.30 seconds). The observed differences concern spatial routing and overlap at a fixed operating point.

The monitored response maps are from counterfactual input replay. The bench provides neither contact classification nor evidence of an improvement in reaching or feeding. The two contrasts already show why keeping activity on its own arm and preserving a readable distinction between simultaneous events are separate measurements.

Verification: subsequent captures of [body inputs](../../walk/results/tentacle_tissue_inputs_20261211T082651878Z_11-29-47.json.gz) and [tissue responses](../../volumes/results/tentacle_tissue_20261211T082555745333Z.json.gz) matched the corresponding original files byte for byte. The observations left all sampled body statistics identical to the earlier spatial regression across the three seeds. All seven exact engine checks passed. Chromium verified both contact pair replays, time scrubbing and the live spatial body on the [tentacle page](../../docs/tentacle/index.html#tissue-topology).
