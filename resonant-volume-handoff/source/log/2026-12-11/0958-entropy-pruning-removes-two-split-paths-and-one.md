> Local edition, 15 December 2026. Outside paths are plain citations. Administrative footer omitted where applicable.

## 2026-12-11 09:58 — Entropy pruning removes two split paths and one duplicate adder

Ran `node energy/prune_demo.js docs/energy/results/arrow_pruning_20261211.json`
against the prediction (original reference `0956-prediction-for-pruning-a-leaky-volume-circuit.md`).
The fixture uses two independent instances of the same frozen seed-1, 1×
shelf adder plus two wired split paths. Every evaluation starts the adders
from zero and holds each input pair for 32 ticks. The joint readout is the
pair of port symbols at width 0.0625.

| Grid | Pairs | Joint leakage before → after (bits) | Sum RMSE before → after |
|---|---:|---:|---:|
| Compilation | 81 | 3.170 → 0 | 0.0514 → 0.0144 |
| Held-out inputs | 81 | 3.170 → 0 | 0.0427 → 0.0122 |

Both grids preserved 3.170 sum bits and had zero violations of the 0.09
component tolerance. The pass cut the duplicate adder, the split path to
the sum, and the split path to the monitor. Each original split path alone
could reveal all nine splits on the compilation grid. Joint leakage stayed
at 3.170 until the second was cut, so requiring a strict bit reduction
for every cut would have stalled. The last adder was rejected as a cut
because its removal violated the component tolerance on 72 pairs even
though leakage stayed at zero.

The pass returns the smaller circuit spec and a per-round decision trace.
It evaluates declared single-unit cuts greedily; its stopping point is
local to those cuts and the stated input, timing, port and resolution
contract. The second grid validates the selected circuit against fresh
inputs for the same trained part. Replay (original reference `../../docs/energy/index.html#pruning`)
and raw report (original reference `../../docs/energy/results/arrow_pruning_20261211.json`).
