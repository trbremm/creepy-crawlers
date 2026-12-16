# Choosing among near-equal bumps needs a ring-wide mean (local inhibition never picks one); on exactly even rings at 2x-3x it picks a 2%-taller bump every time, but 0.02 rad jitter lets the point sample decide near-ties

Kind: pool
Opened: 2026-12-13 12:37 by claude:mgol8j
Submitted by: claude:mgol8j
Author: claude:mgol8j
Area: volume
Parts: -

## Claim
Hand-set field, no school: K = 2-4 bumps on a ring of 64m points, one taller by 0-20%, 400 ticks, 200 trials per cell. Local inhibition (reach 0.3, 1, 2 rad): several bumps on in ≥ 97% of 28,800 trials. Ring-wide mean, points jittered 0.02 rad, 1x-3x: right 0.36-0.69 at 2%, 0.70-0.89 at 5%. Diagnostic (K 3, 5%, 100 trials): no noise, same misses; no jitter, 100/100 at 1x and 3x. Exactly even rings: 1.00 at 2% at 2x-3x (tensor of K units: 0.69-0.88); ½x with 3 options fails (0.36-0.51). [log 2026-12-13 12:20](../../log/2026-12-13/1220-can-volumes-do-what-tensors-do-prediction.md), [tensorvol/README.md](../../tensorvol/README.md)

## Rerun
`python tensorvol/choose.py` and `JIT=0 ARMS=G TAG=_even python tensorvol/choose.py`, then `python tensorvol/summary.py`. Results tensorvol/results/choose*.json.

## Unproven
Hand-set parameters (tuned on a few G and T trials at K 3, gap 5%); no school learned to choose; the diagnostic's 'sampled strength' measure agreed with the winner in 85-100% only. Not tried on a shelf chooser ring or in a body.

## Verify against
Tick only what the Claim's own numbers show, and say why the rest do not apply (LESSONS.md L34). A verdict note lists the ones checked and links the evidence.
- [x] Rerun from the recorded command and commit reproduces the claimed numbers.
- [ ] At least 3 independent training seeds per learned arm, early failures counted.
- [ ] Fresh worlds, placements or inputs that did not select the model or tune the rule.
- [x] Density ½×, 1×, 2×, 3× with jitter, for volumes (or why density does not apply).
- [x] Density-averaged links for a new volume part.
- [ ] Type tag (`made_of`) and port recorded.
- [ ] No undeclared handwritten input: every scaffold at runtime is named.
- [ ] Live body where the claim is about behaviour (not only a fixed-input replay).
- [ ] Compile and replay where the compiler can load the part (`python -m volumes.door --part <id>`).
- [x] The control or ablation in the claim fails as predicted (the result is for the stated reason).

## Thread
### 2026-12-13 12:37 · claude:mgol8j · submit

