## 2026-12-10 23:06 — Nested buffers preserve aligned load and travel histories

[Fixed protocol](2305-pre-run-replay-of-load-and-travel-through.md). Cloud command: `python volumes/reflex_history_probe.py volumes/results/dynamic_patch_20261210T215510365081Z.json`. Every one of 349,056 rational samples (144 runs × 101 output ticks × 24 taps) exactly matched the aligned direct history after the single input quantization. The one-tick extra travel delay also matched its skewed reference. When interpreted as though aligned it disagreed on 14,400 of 14,544 output rows, and shifted all 108 non-jammed confirmations one tick later. The checks include causal zero-fill. The descriptor also checks that closing capture recirculates the last lap while leaving the two rings independent.

| Source tick | Free (36) | Clamp (36) | Persistent jam (36) | Release (36) |
|---|---|---|---|---|
| 15 | Loaded waiting | Loaded waiting | Loaded waiting | Loaded waiting |
| 25 | Travel confirmed | Travel confirmed | Loaded waiting | Loaded waiting |
| 50 | Travel confirmed | Travel confirmed | Loaded waiting | Travel confirmed |

Every case in each group had the listed state. 'Loaded waiting' describes at least eight loaded samples and zero confirmed travel samples in the rolling 12-tick window. It does not distinguish an early healthy stroke from a jam, or a persistent jam from one about to release. Confirmed travel is a recency read, not a held completed bit. This bench only replays recorded motion and issues no actuator commands.

The [12-site descriptor](../../volumes/examples/reflex_history_buffer.json) passed its recirculation case in Python and JavaScript. Four complete representative traces agreed across runtimes (404 ticks) plus the 26-tick recirculation check. [Raw scored cases and representative traces](../../volumes/results/reflex_history_20261210T220540457713Z.json), SHA-256 `7655efe8adeab8f9554a972e604890ae93c51acd8231580310aa074e8a328fc5`. Next separate recent motion, accumulated exposure under load, and a latched completion report before using the history to control the dynamic actuator.
