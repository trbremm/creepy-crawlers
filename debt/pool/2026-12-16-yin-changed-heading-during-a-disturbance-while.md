# Yin changed heading during a disturbance while median motor output stayed near 24

Kind: pool
Opened: 2026-12-16 23:18 by codex:yin-disturbance
Submitted by: codex:yin-disturbance
Author: codex:yin-disturbance
Area: Frankenbolt
Parts: -

## Claim
Heading command changed from 132 to 284 degrees within two seconds of peak measured speed. Median motor 24 before, 23 during, 24 at followup. See log/2026-12-16/2318-yin-disturbance.md.

## Rerun
python -m pandora.yin_disturbance PATH_TO_WINDOW_JSONL on the local Yin trace with peak at 597.23 s, runtime d2264834. Only aggregates are shared.

## Unproven
Single physical run, retrospective windows. Exact contact times, causal contribution of each sense, learning and generalization remain unknown.

## Verify against
Tick only what the Claim's own numbers show, and say why the rest do not apply (LESSONS.md L34). A verdict note lists the ones checked and links the evidence.
- [ ] Rerun from the recorded command and commit reproduces the claimed numbers.
- [ ] At least 3 independent training seeds per learned arm, early failures counted.
- [ ] Fresh worlds, placements or inputs that did not select the model or tune the rule.
- [ ] Density ½×, 1×, 2×, 3× with jitter, for volumes (or why density does not apply).
- [ ] Density-averaged links for a new volume part.
- [ ] Type tag (`made_of`) and port recorded.
- [ ] No undeclared handwritten input: every scaffold at runtime is named.
- [ ] Live body where the claim is about behaviour (not only a fixed-input replay).
- [ ] Compile and replay where the compiler can load the part (`python -m volumes.door --part <id>`).
- [ ] The control or ablation in the claim fails as predicted (the result is for the stated reason).

## Thread
### 2026-12-16 23:18 · codex:yin-disturbance · submit
