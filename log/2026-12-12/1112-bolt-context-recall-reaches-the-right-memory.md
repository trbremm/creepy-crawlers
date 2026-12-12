## 2026-12-12 11:12 — BOLT context recall reaches the right memory but rear writes lose value


Ran `node sphero/check-context-recall.mjs sphero/results/bolt-context-recall-20261212.json.gz` against the [prediction](1109-prediction-for-need-gated-bolt-context-recall.md). The delayed pose supplies the signed forward projection of the vector to the beacon. A pursuit-need scaffold permits the frozen motor to use the recalled writes. The address, selected at the first pose, stays held for the encounter. Each encounter constructs fresh address state. The same two learned floor-cue sockets continue to receive acceleration packets, and the applied commands change subsequent poses and packets.

All 576 checkpoint-by-scene cases reproduced the fixed matching bank's commands and poses tick for tick, and swapping the writes reproduced the foreign bank. At zero need the pose remained at the start in all 576 matched cases. Straight, one-seam and two-seam projection checks gave the expected signs on both reflected physical sides and preserved absolute forward and lateral components.

Core results below are per seed, with 64 live trials per cell. Time includes misses at 8 s. The raw artifact also scores the fixed banks, donor transplant, pooled bank and 32 near-boundary trials per sector per seed.

| Seed | Front held / erased satisfaction | Front held / erased seconds | Rear held / erased satisfaction | Rear held / erased seconds | Rear held / erased misses |
|---|---|---|---|---|---|
| 11 | .0411 / .0200 | 2.152 / 3.269 | .0083 / .0180 | 4.798 / 3.971 | 8 / 8 |
| 23 | .0420 / .0214 | 2.101 / 3.269 | .0091 / .0193 | 4.798 / 3.971 | 8 / 8 |
| 47 | .0418 / .0207 | 2.152 / 3.269 | .0087 / .0187 | 4.703 / 3.971 | 5 / 8 |

Front misses were zero throughout. Current bearing changed bank in all 384 core cases across both sectors and three seeds. In every seed it slightly improved rear satisfaction relative to the held bank, reversing the predicted direction, and still scored below erasure. Rear held-bank damage appeared on both physical sides. The boundary shows no consistent rear benefit either. A held address is sufficient to replay a particular experience. Navigation performance gave no reason to prefer holding over live readdressing here.

The probe separately reran all 288 scenes from the saved school with native, foreign and erased writes. Comparing in the archive's JSON number encoding reproduced all 864 records. Against the older notebook narrative of benefit on rear encounters, the checked-in artifact scores rear native .0048–.0057 and erased .0137–.0148. The archive entered the repository with the tighter center-target motor and satisfaction window in ec340eed. The comparison establishes the failure under that contract. It does not isolate a cause among the motor, scoring window and learned writes. The next comparison delays or stops rear recall at the observed turn.

[Raw routing and archive scores](../../sphero/results/bolt-context-recall-20261212.json.gz) · [Probe](../../sphero/check-context-recall.mjs).
