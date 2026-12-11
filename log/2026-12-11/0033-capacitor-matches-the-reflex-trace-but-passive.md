## 2026-12-11 00:33 — Capacitor matches the reflex trace but passive leakage loses requests

Ran the [pre-logged substitution](0031-pre-run-capacitor-substitution-at-the-signed.md) with `/workspace/work/motor-venv/bin/python volumes/reflex_capacitor_probe.py`. The reusable `signed_trace` module in `volumes/examples/capacitor.json` centers a bounded store and takes only the signed input and armed-state sockets. The supervisor still owns direction, actuation, delayed relief, and the optional pending hold. The compatible module uses effective gains of 9/8 and 1/2. It matched every field of the stock trace across 192 pairs and 23,040 compared ticks, covering both signs, three delays, four strengths, repeated inputs, and blocked-release cases with and without the exact beat hold.

| Fixture | Stock and compatible, correct realized act | Passive, correct realized act | First act tick, stock vs passive |
| --- | ---: | ---: | --- |
| Compact, four consecutive pulses | 18/18 | 18/18 | 2 vs 3 |
| Sparse, four pulses 12 ticks apart | 18/18 | 0/18 | 8–9 vs none |
| Isolated subthreshold request | 18/18 | 0/18 | 8–9 vs none |
| Strong request, blocked until tick 40 | 18/18 | 0/18 | 42 vs none |

For compact bursts the passive arm produced zero repeats and zero opposite acts, against six of each for stock. It met the sparse-filtering criterion and failed the recovery criterion. The tuning changes the job the circuit can do. Use the compatible adapter as the exact reference, and study passive retention separately as a timing filter feeding a circuit that can hold a committed request.

The first run surfaced a duplicate result-metadata key, fixed before collection. The final [per-case traces and compiled programs](../../volumes/results/reflex_capacitor_20261210T233242219963Z.json) come from the extracted reusable descriptor module. JavaScript replay matched its signed output in 144 cases and 17,280 ticks within 1.43e-14. The seven engine checks and the independent 2,304-store-tick capacitor bench passed. These actuator experiments model enablement and delayed relief. A dynamic body and a trained spatial implementation remain separate tests.
