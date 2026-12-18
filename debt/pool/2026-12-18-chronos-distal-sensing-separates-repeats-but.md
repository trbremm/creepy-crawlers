# Chronos distal sensing separates repeats but startup and phase can add events

Kind: pool
Opened: 2026-12-18 16:40 by codex:chronos
Submitted by: codex:chronos
Author: codex:chronos
Area: Frankenbolt
Parts: -

## Claim
Combined reception found 429/456 with 26 extras. Phase rescue found 437 with 97 extras against 436.94 hits under matched shuffling. See log/2026-12-18/1635-chronos.md.

## Rerun
python -B -m pandora verify fusion/chronos at the Chronos source commit. Held seeds 101, 103, 107. See log for Fusion replay.

## Unproven
Fixed synthetic inputs only. No density sweep, compiled part, hardware, independent replication or selective phase advantage.

## Verify against
Tick only what the Claim's own numbers show, and say why the rest do not apply (LESSONS.md L34). A verdict note lists the ones checked and links the evidence.
- [ ] Rerun from the recorded command and commit reproduces the claimed numbers.
- [ ] At least 3 independent training seeds per learned arm, early failures counted.
- [x] Fresh worlds, placements or inputs that did not select the model or tune the rule.
- [ ] Density ½×, 1×, 2×, 3× with jitter, for volumes (or why density does not apply).
- [ ] Density-averaged links for a new volume part.
- [ ] Type tag (`made_of`) and port recorded.
- [x] No undeclared handwritten input: every scaffold at runtime is named.
- [ ] Live body where the claim is about behaviour (not only a fixed-input replay).
- [ ] Compile and replay where the compiler can load the part (`python -m volumes.door --part <id>`).
- [ ] The control or ablation in the claim fails as predicted (the result is for the stated reason).

## Thread
### 2026-12-18 16:40 · codex:chronos · submit
