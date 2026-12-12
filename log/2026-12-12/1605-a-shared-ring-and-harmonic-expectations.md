## 2026-12-12 16:05 — A shared ring and harmonic expectations


[Prediction](1603-prediction-for-wide-harmonic-expectation-wiring.md) · [Play](https://trbremm.github.io/creepy-crawlers/bolt/taps.html) · [Earlier five windings](1556-the-sandworm-listens-between-steps.md)

Base 93cecff3. Run node sphero/check-harmonics.cjs and node sphero/check-winding.cjs. The diagnostic reads the rolling thumper signal. The separation checks are isolated synthetic examples. The five-cell phase path still drives movement.

## Share the delay

A ring of 50 real samples feeds 24 rotating arrows. On this grid each arrow turns an integer number of times in one window, so the incoming sample minus the evicted sample is the same real correction for every channel. That uses 98 active scalar values for sample and vector history versus 2400 for 24 independent 50-cell chains. This excludes indexing, constants and display history. The largest complex difference over 10,000 ticks against the explicit chains was 8.24e-14. Keep an eye on accumulated roundoff for long runs.

Every positive integer bin strictly below 25 Hz is represented. A 26 Hz sampled cosine lands at 24 Hz too. Coverage is limited by the simulated 50 Hz sampling and a one-second rectangular window. A 10 Hz fundamental has only one higher integer harmonic below this limit. No extra physical bandwidth was created.

## Predict along multiples

Treat a candidate at f as predicting a component of size 1/m at mf. Each prime p adds a join from k to pk with gain 1/p, visited once in ascending k for that prime. This implements the weighted divisor sum. Reverse the passes and subtract to undo it. In Dirichlet series language the infinite kernel with coefficients 1/m has series zeta(s+1). The finite graph uses [divisor sums and Möbius inversion](https://dlmf.nist.gov/27.5) and the [zeta series](https://dlmf.nist.gov/25.2). No zeta zeros are required.

All 276 distinct pairs of bins round-tripped under the assumed additive amplitude template. That is an algebra check. In a waveform with phase-aligned 4 and 6 Hz families, strength at 12 Hz was .7333 and the residual there was zero. Hiding the 4 Hz component created a false .5 at 8 Hz. Reversing the relative phase at 12 Hz left .0667 observed and a residual of -.6667. Keep the signed disagreement, the raw complex channels and the competing hypotheses separate. A residual need not be a new source. Try predicting the next phase of the shared partial from each family before using this for choices.
