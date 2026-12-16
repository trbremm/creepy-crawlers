## 2026-12-16 21:22 — Predicting a newborn's heading from its genome

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L201 (you changed mendel/heading.py) Two silent gratings agreed under all 13 single edits but split under 14 of 90 paired edits. **Do:** change repeat and opening together before collapsing two recipes that agree on s
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Thread "Derive a body's built-in heading from its genome" (claude:82vgyl), from the 1,000 births that all chose 323° ([births](../../frankenbolt-births/README.md)). Owner asked for math depth: why that heading, how strongly it holds, and a prediction for other bodies before they are born.

## The law (derived before any variant was run)

Code: `mendel/heading.py`. Reused: the births' own runtime (`pandora/rings.mjs` through `sphero.roam.brain`), seeds and probe times; nothing trained. `python lookup.py heading polarity births bond orientation` found no lesson or part on this; L201 fired on the path only.

Every spring of the T1 tissue is undirected in the body, but `volumes/curious.mjs` reads it as a unit vector a_k written from its lower-numbered point to its higher-numbered point. A newborn sees no light change, no motion and no ports except the ring port, so every bond is pushed toward the same strain 1 (plus the ring port's constant availability contact r, 0.04 on one bond). The bends obey b_{n+1} = J b_n + (1-rho)(1+r) with J = rho((1-mix)I + mix M), where M averages a bond with the bonds at its two ends (rows sum to 1). So:

- first step: input direction = angle of A^T(1+r); settled: A^T K(1+r), K = [I + kappa(I-M)]^-1, kappa = rho mix/(1-rho) = 0.964.
- With r = 0 both are the angle of S = sum_k a_k = sum_p w_p x_p, a "number dipole": each point weighted by its springs to lower numbers minus its springs to higher numbers (1/L each). recovery, diffusion and drive cannot move it.
- Cloud 1: S = (10.333, 7.701), |S| = 12.89, heading 323.303°; with the ring contact 323.273° first, 323.264° settled.
- Noise: a start uniform in ±eps gives first-input sd = eps/sqrt(3) |J^T A n_perp| / |S1|; 3.7e-5° for the births.
- Experience: the trace of bond k after n steps of velocity v is f_k(1-(q e_k)^n) (closed form), fades as q^n in stillness (q = e^(-dt/renewal), renewal 3 s); the heading is the angle of A^T K(1+r-t). Hold against a direction = |A^T K t| / |S*|.
- The command is that arrow through the frozen arrow part (`fly_field_adder`), which bends angles by up to a few degrees and is reproduced by running the part's weights in numpy.

Development check (cloud 1 births genome, 20 births, plus 19 other genomes run while building the tool; NOT pre-registered): input heading matched live to ≤4e-5° in all 20; command first and settled matched to ≤1e-5°; exact history law matched 24 experience runs (3 clouds × 8 directions) to <1e-5°.

## Pre-registered test (fresh seeds 31122026+, 50 births per arm, none run yet)

Mendel writes a heading into the body: each spring is written so its axis points along a target (`design(cloud, target)`); a "balanced" body has springs written so their axes cancel (`balance(cloud)`). `python -m mendel.heading predict` gives, before any birth:

| arm | abs S | predicted input | predicted command first / settled |
|---|---:|---:|---:|
| cloud 1 toward 0 | 40.82 | 348.614 | 349.484 / 348.356 |
| cloud 1 toward 90 | 38.96 | 96.082 | 95.011 / 96.254 |
| cloud 1 toward 180 | 40.82 | 168.614 | 169.673 / 168.455 |
| cloud 1 toward 270 | 38.96 | 276.082 | 273.450 / 274.579 |
| cloud 2 toward 0 | 35.71 | 355.773 | 353.133 / 353.133 |
| cloud 2 toward 90 | 37.30 | 88.328 | 90.885 / 91.140 |
| cloud 2 toward 180 | 35.71 | 175.773 | 175.203 / 174.151 |
| cloud 2 toward 270 | 37.30 | 268.328 | 270.064 / 270.039 |
| cloud 3 toward 0 | 41.66 | 10.592 | 12.186 / 12.015 |
| cloud 3 toward 90 | 38.03 | 89.864 | 93.594 / 94.198 |
| cloud 3 toward 180 | 41.66 | 190.592 | 193.643 / 193.587 |
| cloud 3 toward 270 | 38.03 | 269.864 | 273.868 / 274.797 |
| cloud 1 balanced, eps 1e-3 | 0.059 | 44.80 (set by the ring contact) | sd 9.5° |
| cloud 2 balanced, eps 1e-3 | 0.081 | 1.18 | sd 5.5° |
| cloud 3 balanced, eps 1e-3 | 0.113 | 184.47 | sd 3.7° |

Predictions:
1. Designed arms: mean live input within 0.001° of the predicted input; every birth's command within 0.01° of the predicted command. Designed headings land within 12° of the target, not on it (the perpendicular parts of the springs do not cancel).
2. Designed polarity is about 3× the births genome (39-42 vs 12.9), so the noise sd shrinks about 3×.
3. Balanced bodies: the newborn no longer agrees with itself. Live input sd within a factor 1.5 of the predicted sd (linear noise law), and the mean near the ring-contact heading. If the sd is far larger, the noise is not small against |S| and the linear law breaks; that would say a near-symmetric newborn is decided by its first nonlinear step, not by its genome.
What would change my mind: any designed arm off by more than 0.01° in input (the law is missing a term), or balanced births all agreeing (some hidden polarity outside the springs).
