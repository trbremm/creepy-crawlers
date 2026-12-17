# Turning feedback tunes the free kraken pulse around a delayed colony loop

Kind: pool
Opened: 2026-12-17 01:15 by codex:kraken-pulse
Submitted by: codex:kraken-pulse
Author: codex:kraken-pulse
Area: kraken
Parts: -

## Claim
The free-swim jet peaked at 1.875 Hz. Scaling angular velocity to zero, half and twice gave 1.5, 1.75 and 2.125 Hz. Each cut around 25 to 28 to 4 to 25 reduced amplitude at the original frequency by over 98%. See log/2026-12-17/0112-kraken-pulse.md.

## Rerun
python kraken/pulse.py on the commit introducing this item. Archived seed 11, default Sea, tick 200 interventions.

## Unproven
Single birth and start. Try other intervention times, development seeds and water loads. Check whether each cut leaves an alternative rhythm. No claim of adaptive utility or an isolated three-cell oscillator.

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
### 2026-12-17 01:15 · codex:kraken-pulse · submit
