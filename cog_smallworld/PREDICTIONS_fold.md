# Learned fold: let the sheet choose its own long-range contacts
Written 2026-12-05 ~11:55 UTC, before any run (only 20-step smoke tests of the code, discarded).

Idea (owner, from the small-world result): like DNA loops or a protein fold, keep the chain local and ordered but let
a few distant cells touch, and let training choose which. Code: `fold.py`.

- LF: V4 sheet + shortcut slot; each cell's shortcut input is a soft, trainable pick of one non-neighbour cell
  (softmax over sources, temperature annealed 1 -> 0.05 so each pick becomes one-hot), times a trainable gate.
  An L1 cost (1e-3 per open gate) makes each contact pay for itself.
- F2 / F9: retrain from scratch with only LF's top-2 / top-9 contacts as hard links. Same budget as random S1 (2) and S5 (9).
- Same task, recipe and seeds 0-2 as smallworld.py. Random-placement baselines (3-seed means, mean over 9 exams):
  S1 0.133, S5 0.136, S20 0.125; ordered sheet S0 0.191; read-out moved NEAR 0.137.

## Predictions
- P-F1: learned placement beats random at the same budget: F2 < S1 and F9 < S5 on the 9-exam mean (3-seed means).
- P-F2: the learned contacts solve the commute: in at least 2 of 3 seeds, at least 6 of the top-9 contacts have their
  target in the far region (t >= 12, the read-out is at t = 17) and their source at t <= 9 (inputs or just after).
- P-F3: with only the top-9 contacts, mean input -> read-out hops <= 5 in every seed (random 9 links gave 6.9-10.5).
- P-F4: the soft LF volume itself scores <= 0.13 on the 9-exam mean (as good as 35 random links).
- P-F5: still no extrapolation to stronger gravity: every lobe >= 0.20 at g2.5.
If P-F2 fails (contacts land elsewhere, e.g. loops inside the future block or between the canals' order layers), that
is the interesting case: it would point at what the "long links help beyond distance" effect is.
