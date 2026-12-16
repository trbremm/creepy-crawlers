# Yin box run produced estimated opposing returns but no matched distant controls

Kind: pool
Opened: 2026-12-16 23:36 by codex:yin-box
Submitted by: codex:yin-box
Author: codex:yin-box
Area: Frankenbolt
Parts: -

## Claim
59 estimated opposing return samples and zero matched controls. See log/2026-12-16/2334-yin-box.md.

## Rerun
python -m pandora.yin_box WINDOW_JSONL with the local single box trace from runtime 865f4929. See frankenbolt-partner-thump/yin-box.json.

## Unproven
Position estimates lack external validation. No comparison establishing a spatial representation was possible.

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
### 2026-12-16 23:36 · codex:yin-box · submit
