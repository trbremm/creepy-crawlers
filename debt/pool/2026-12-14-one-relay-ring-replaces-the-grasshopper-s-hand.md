# One relay ring replaces the grasshopper's hand sine sway and its seam switch; with a range cell schooled on that sway it ties or beats the sine in the live pond

Kind: pool
Opened: 2026-12-14 02:06 by claude:b88n99
Submitted by: claude:b88n99
Author: claude:b88n99
Area: hopper
Parts: range_avg_ring_s1,range_avg_ring_s3

## Claim
`SWAY=ring` (hopper/peer.py RingSway): relay_avg_s3 x 10 closed through a half-turn seam. The triangle (mean of its slices, scaled by the
ring's own mean |x|, gain 1.45) sways the head, and -sign(slice 4) switches the parallax seam. Both replace the hand sine `sway()` and `seam_sign()`.
With a range cell schooled on that sway (range_avg_ring_s1, s3), on 64 paired worlds (700-763), leaves eaten ring minus sine:
seed 1 -0.06 / +1.12 / +0.06 / +0.48, seed 3 +0.75 / +1.34 / -0.64 / +1.28 at 1x / 2x / 3x / ½x (sem .2-.4).
Cuts at 1x: no sway -6.8 / -6.1 leaves; seam held still -6.4 for seed 1 but -0.1 for seed 3 (seed 3 does not use the seam).
[Log](../../log/2026-12-13/2224-grasshopper-sway-and-parallax-seam-from-one.md)
Added before any verdict (12-14): `PEERSTOP=line` ends the peer when the ring's birth kick reaches the end of a 54-slice relay line
(one compare copy). That replaces the hand PEER_T counter: identical at 1x (64/64 worlds, both seeds), -0.17 to +0.38 at 2x-3x (sem ~.3).
[Log](../../log/2026-12-14/0337-grasshopper-peer-duration-from-a-relay-line.md)

## Rerun
`SWAY=ring RANGE='range_avg_ring_s{k}' ARMS=parts KS=k MS=1,2,3,0.5 WORLDS=64 python hopper/hopper.py eval` against
`SWAY=sine ARMS=parts KS=k ...` (range_avg_v3), k = 1, 3. Range school: `SWAY=ring TAG=_ring SEED=k EYE=k STEPS=8000 python hopper/range_school.py`.
Isolated: `python hopper/sway_eval.py` (old parts) and `scan` (constants). Cuts: `GSW=0`, `KSEAM=-1`.

## Unproven
Only 2 of 3 range seeds work (seed 2's eye chi_mirpair_s2 is dead under either sway; chi_mirpair_s4 is not in the repo), so 3 seeds
are not met. KSEAM and GSW were picked by a scan at 1x on range seed 1 (scene seed 99), not on the test worlds. The range parts miss
their own isolated bar at 3x upstream, as the sine-taught ones do. The board has not been compiled. Same 64 worlds for every row.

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
### 2026-12-14 02:06 · claude:b88n99 · submit

### 2026-12-14 08:39 · claude:b88n99 · submit
Adds FACESTOP=parts (peer.FaceGate: two compare copies for |angle|<.06 + 10-slice relay line for held, untrained). Centres as well as the hand rule at 1x-3x; leaves vs hand face (64 paired ponds): seed 1 -1.61/+.08/+.05 (1x/2x/3x), seed 3 -.08/-.03/-.28; 1/2x fails. Seed 1's 1x loss also appears with the hand rule held 25-45 steps (FACEHOLD, 16 worlds): range seed 1 learned the hand face's settle, not the gate's. Not proven: range schooled on the gate's own face. Log 2026-12-14/0816.
