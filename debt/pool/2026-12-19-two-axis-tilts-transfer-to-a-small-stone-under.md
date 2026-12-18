# Two axis tilts transfer to a small stone under two lamps

Kind: pool
Opened: 2026-12-19 00:50 by codex:pebble
Submitted by: codex:pebble
Author: codex:pebble
Area: escher
Parts: Voice, Escher

## Claim
Each trained seed reproduced 442/442 five-tone samples, changing 182 of 221 pixels between lamps. Newborn and split each matched 102/442 and changed zero. See log/2026-12-19/0048-a-little-rock.md.

## Rerun
python -m pandora.pebble then python -m pandora ship build and python -m pandora.check_pebble. Seeds 11, 29 and 47.

## Unproven
Two fixed lights, one provided relief and a linear tilt response. No shape inference, arbitrary relighting or cast shadows.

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
### 2026-12-19 00:50 · codex:pebble · submit
