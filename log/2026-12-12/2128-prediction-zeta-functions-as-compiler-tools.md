## 2026-12-12 21:28 — Prediction: zeta functions as compiler tools (loop zeta of the dial ring, zeta of the shelf)


Thread "Research zeta functions for the compiler" (owner 12-12 21:17/21:24: "Do you see any potential application for zeta? ... run a line of
research there"). Role: RESEARCHER. Debt item `debt/research/2026-12-12-zeta-functions-as-compiler-tools-loop-zeta-of.md`.
Earlier zeta work, both negative: relay first-arrival weights (LOG 2026-12-12 19:55, `volumes.scale_probe`) and zeta-curve socket
placement on `codex/zeta-loop-layout` (LOG 2026-12-11 10:55 on that branch: zeta placements tie shuffled sockets). This line does not use
the Riemann zeta as a curve or a shape. It uses what a zeta function is: a generating function over "prime" pieces (prime loops of a graph,
or irreducible parts of the shelf).

### Test 2: loop zeta of a board (done first, more likely to pay)

Data: the choice dial ring (`decide/dial.py`, twoway_s1-3, 12 slices) and the energy-kit outcome on branch `claude/project-thread-tk7003`
(`energy/results/dial_kit.json`, 36 rings: 3 parts x 6 clouds at ½x, 2 clouds at 1x/2x/3x; outcome = share of 32 heads alive after
1000 random ±1 ticks). That study found plain spectral radius of the forward step (rho .78-.91) does not separate ½x from 1x.
Re-derived from its JSON before running anything here (Spearman with alive): all 36 rings rho_med +.11, tilt_max -.62, cnt_min +.73;
within the 18 ½x rings rho_max -.70, rho_med -.47, tilt_max +.65 (more lopsided rings keep MORE heads: the opposite of the earlier reading).

Measures, each computed from the same linearized step J (forward and backward ring, head at each of the 12 slices), before any run:
- baselines: rho(J) median and max; points per slice; slice tilt; number of links; total loop weight trace(J^n) at n = 12.
- Z1, the dynamical (Artin-Mazur/Ruelle) zeta at z = 1: log zeta(1) = -log|det(I - J)|, the weighted count of ALL closed loops.
- Z2, the Ihara (non-backtracking) zeta: spectral radius of the weighted non-backtracking edge operator B (loops that never step
  straight back), and log zeta_B(1).
- Z3, the winding zeta (an L-function with a character on the ring): put a phase e^(i theta) on links that cross the seam between slice 11
  and slice 0; rho(theta). The loops that go AROUND the ring are separated from the loops that stay local. Summary: the drop
  rho(0) - rho(pi) (how much of the loop weight needs to go round).

Note before running: Z1's poles are exactly 1/eigenvalues of J, so its leading pole is 1/rho. Any zeta number is a function of a spectrum
(of J, of B, or of J twisted). A zeta measure can beat rho only through the NON-leading part of the spectrum or through B / winding.

Predictions (could fail):
P2a. Z1 adds nothing over rho: |Spearman(Z1, alive)| within ½x is within .1 of rho_max's .70. (I expect this, because J has a leak term
     that puts many eigenvalues near 1 and those dominate log det.)
P2b. The Ihara rho(B) separates ½x from 1x better than rho(J) (AUC >= .8 vs rho's), because sparse ½x clouds lose many non-backtracking
     paths while keeping the immediate back-and-forth.
P2c. The winding drop is the best of the zeta numbers within ½x (|Spearman| >= .7) because a head is a pattern that travels round.
P2d. None of the zeta numbers beats the plain cloud counts (cnt_min / tilt) across all 36 rings. If all of P2b-c fail, the zeta adds
     nothing for this board and I say so.
Selection vs test: the 36 rings were measured before this hypothesis existed (no selection on them). A second, fresh set of cloud seeds
(6-11 at ½x, recomputed walk outcome) is the held-out test for whichever measure looks best on the first set.

### Test 1: zeta of the shelf (lighter)

Primes = jobs (capabilities) with a ready part that is not declared as built on other ready parts (`stands_on`, `from_part`, `base`);
cost = learned numbers (or points) of the cheapest ready part per job. Z(s) = sum over boards of cost^-s; for boards as multisets of parts it
equals the Euler product over primes. Predictions: P1a. The Euler product reproduces enumerated counts exactly (an identity, a check of the
code, not of the idea). P1b. The pole/saddle estimate of the count within budget B is within 2x of the enumerated count for budgets of real
creatures. P1c (honest prior): it adds no information beyond counting; its value would be speed (closed form instead of enumeration) and a
growth exponent per budget. A "composite in disguise" test needs behaviour (does a pair of parts reproduce the new part's input-output map),
which a zeta cannot see.
