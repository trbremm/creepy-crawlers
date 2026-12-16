## 2026-12-16 22:33 — Prediction: overlapping harmonics against inertial criticality


Owner 22:31: "our criticality has too much inertia, I want to explore the moire and zeta and eigen of it all in different spaces, in the information domain, space domain, time. I think a big explosion would happen if many different harmonics could neatly overlap and guide boundaries to sustain productive criticality." 22:31: "we might also need to go big to try".

Lookup (`python lookup.py criticality gain modulation harmonics`, `moire edge chaos homeostasis`): nothing on the shelf. Reused instead: criticality-school-01 (gain is set from outside; bends persist after exposure; modes decay by step 100), frankenbolt-harmonics (harmonic orders reach the stem only through saturation), the zeta line (dynamical zeta at 1 as an instrument), L72/L98 none apply directly.

## Reading of the idea

"Inertia" = a volume that has to *adapt* its gain to stay at the edge (homeostasis) lags whenever the world changes, and one tuned by hand only sits at the edge for one input level. The owner's guess: if several harmonics (in space, in time, in information) overlap like a moiré, the edge is no longer a *state* the volume must reach but a *boundary* that sweeps through it. Some region is always at the edge, whatever the input, so nothing has to be adapted.

## Design

Material: a point cloud of N points in a cube, each linked to its 12 nearest neighbours with signed weights averaged over neighbours (density rule), scaled so the link matrix has spectral radius 1. x' = tanh(g_i(t) · W x + b_i u + noise). Mendel card holds the cloud and the harmonics (frequencies = pitches); Pandora route `--test chorus`. No LLM anywhere; the hive is not called.

World: input bit stream b_t (±1) at amplitude A that switches between quiet (0.15) and loud (1.5) every 1,500 ticks. Loud input saturates tanh and pushes a fixed-gain volume subcritical; quiet lets it ring.

Arms (all centred on the same mean log gain; harmonic arms matched in the variance of log g):
1. fixed g = 1
2. homeostasis slow (each unit nudges its own gain toward a target activity; time constant ~1,000 ticks): the "inertial" criticality
3. homeostasis fast (~30 ticks)
4. time harmonics only (whole volume breathes, 4 incommensurate frequencies)
5. space harmonics only (static moiré of 4 plane waves: fixed hot and cold zones)
6. moving moiré (4 travelling plane waves, incommensurate): boundaries sweep
7. same, commensurate (periodic)
8. eigen moiré: the volume's own lowest graph-Laplacian modes, each at its own frequency (N <= 4,000)
9. moving moiré with units shuffled (same signal per unit, no spatial coherence): KEY control for "boundaries"
10. iid gain noise, matched variance
11. information harmonics: gain modulated by Walsh characters (parities) of the last 6 input bits
12. same Walsh modulation driven by an independent bit stream (control for 11)

Measures (readers fitted on one stream, scored on a fresh stream with new bits and noise; 300 sampled units, ridge):
- memory capacity MC = sum over delays 1..30 of r^2 for b_{t-d}
- parity capacity XC = sum over delays 1..10 of r^2 for b_{t-d} * b_{t-d-1}
- both in "just switched" windows (first 300 ticks after a switch) and "settled" windows (last 600), per regime: inertia = settled minus just-switched
- largest Lyapunov exponent per window from a twin trajectory (0 = edge)
- share of units whose effective gain g * tanh' lies in [0.9, 1.1] (the edge band) and how far that band moves per tick
- eigen and zeta instruments on N = 1,000 snapshots: Jacobian spectrum and log|det(I - J)|

Sizes 1,000, 4,000, 16,000 points ("go big"); 3 seeds each.

## Predictions

P1 Slow homeostasis shows inertia: MC dips after each switch (loud→quiet especially, where it overshoots supercritical), larger dip than fixed.
P2 Fast homeostasis has no dip but lower settled MC than slow (it chases the input and forgets it).
P3 Moving moiré keeps Lyapunov closer to 0 in both regimes than fixed and has a smaller switch dip than slow homeostasis. I expect its settled MC to be *lower* than fixed in quiet (the reader is fixed while the gains move), so the "explosion" may show in parity capacity and robustness, not raw memory.
P4 Shuffled control loses part of the moving moiré's benefit in Lyapunov-across-regimes? I expect not much (marginal gain distribution is the same); if shuffled matches moiré, boundaries are not doing the work.
P5 Time-only breathing is worst of the harmonic arms (whole volume flips together).
P6 Information harmonics raise parity capacity (they inject input nonlinearity), the independent-bit control does not.
P7 Space arms gain relative to time-only as N grows (more zones and boundaries); time-only does not change with N.

What would change my mind about the owner's idea: if the shuffled control equals the moving moiré everywhere, or iid noise does as well, the benefit is the spread of gains, not overlapping harmonics guiding boundaries.

Prior art pointers (to learn from, not verdicts): intrinsic-plasticity reservoirs (Triesch 2005), dynamic range at criticality (Kinouchi and Copelli 2006), quasicriticality with external drive (Williams-García et al. 2014), Griffiths phases from spatial heterogeneity (Moretti and Muñoz 2013) which is close to "static moiré".
