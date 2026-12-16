# A still T1 newborn's heading is the direction of the sum of its spring arrows (read lower- to higher-numbered point), predictable before birth to 0.00004 degrees

Kind: pool
Opened: 2026-12-16 21:28 by claude:82vgyl
Submitted by: claude:82vgyl
Author: claude:82vgyl
Area: mendel/heading.py
Parts: -

## Claim
Law in `mendel/heading.py` (derivation in frankenbolt-heading/README.md): a still newborn's motor input points along A^T(1+r) at step 1 and A^T K(1+r) settled (K = [I+kappa(I-M)]^-1); with r = 0 both are S = sum of spring arrows read lower- to higher-numbered point. Through the frozen part it predicts the command. Development: 20 bodies x 20 births, input <= 4.4e-5 deg, command <= 4.2e-5 deg. Pre-registered: 12 designed headings x 50 fresh births, input <= 2.4e-6 deg, command <= 3.4e-5 deg. Failed prediction: balanced bodies do not scatter; 100/150 never move, 50/50 creep off at 193.1-193.2 deg (command law 193.17). Logs: log/2026-12-16/2122-*, 2128-*.

## Rerun
`python -m mendel.heading run OUT` (seeds 20261216+) and `python -m mendel.heading fresh OUT` (seeds 31122026+); compare to frankenbolt-heading/development.json and fresh.json. `node docs/frankenbolt/heading-check.cjs`.

## Unproven
Only the T1 tissue (clouds 1-3) with light constant and no sensory ports; ring memory output assumed at rest (zero); experience law checked with rings cut only. No physical robot. Bodies are grown by a copy of the growth steps (main's Mendel growth is broken, debt/tech/2026-12-16-mendel-cannot-grow-the-t1-body-on-main.md). The 12 designed arms are 6 mirror pairs.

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
### 2026-12-16 21:28 · claude:82vgyl · submit

