## 2026-12-10 22:51 — Local actuator travel confirms while strain reports load

[Fixed protocol](2233-pre-run-mechanical-confirmation-for-the-pending.md). Cloud command: `/workspace/work/motor-venv/bin/python memory/mechanical_confirmation_probe.py`. The fitted local axis used the hub origin and axial marker. The third marker was sampled but is unnecessary for this one-axis projection. The reported state is based on a measured, noisy point configuration delivered after three ticks. The fixtures prescribe quasistatic strokes, use a fixed artificial plant condition, and do not simulate strain-wave propagation or make slow relief emerge from elasticity.

| Confirmation readout | Accepted-status correct / 216 | Exactly one realized act / 288 | Recovered from initial block / 144 | Duplicate before first relief |
|---|---:|---:|---:|---:|
| Oracle actuator status | 216 | 288 | 144 | 0 |
| World-frame travel | 180 | 216 | 72 | 0 |
| Ambient MLS axial strain | 144 | 144 | 144 | 144 |
| Insulated MLS axial strain | 144 | 144 | 144 | 144 |
| Hub-relative actuator travel | 216 | 288 | 144 | 0 |

All 288 local-travel traces exactly matched the oracle. Global travel misidentified 36/72 blocked sensor cases as accepted when the base drifted, then held in 72 blocked-loop cases. Both strain classifiers identified clamp load in 216/216 sensor cases, but all 72 freely moving cases lacked enough axial strain to acknowledge a stroke. Those missed reports admitted duplicates and opposite acts in every free-terminal loop. Ambient neighborhoods borrowed 120,576 cross-boundary neighbor references and read median clamped strain 0.07125, while insulated neighborhoods borrowed zero and read 0.13325. This fixture's axial threshold still classified load correctly with ambient neighborhoods. The effect of insulation here is preserving the strength of the load readout.

Result: split the local actuator socket into motion completion and load. Both are measured in the material or hub's reference coordinates. The beat clock handles waiting. Future dynamic checks need a plant that can deform, fail, and shed load over time, including load on a physically blocked actuator.

[Raw output](../../memory/results/mechanical_confirmation_20261210T213310362465Z.json), SHA-256 `94bf24f50e4bec5009c58e7e0b780860d2d4d7946d2159955442169230f0958e`. Verified 216 unique sensory cases, all 1,440 exact loop replays from recorded measurements, and independent regeneration of a matched sensor group.
