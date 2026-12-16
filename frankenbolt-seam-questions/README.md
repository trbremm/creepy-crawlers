# Could one seam ask another to read a harmonic?

[Prediction](prediction.md) · [Probe](probe.py) · [Results and example](results.json) · [Original experiment](../frankenbolt-aster-survival/README.md)

Run `python -m frankenbolt-seam-questions.probe` from the repository root. This is a fixed-history observer. Each of the 16 original survival twins must reproduce its recorded trial. No new behaviour or live routing was installed.

At each return, choose the bond with the largest absolute surviving contribution to the forecast. At that bond compare the full forecast with withholding only this trace's present first or second sine/cosine pair. Keep the constant term. These are angular modes of delivered roll relative to earlier velocity. Intervening writes can mix modes. This tests the surviving readout, not deletion of a band at birth.

372 of 3,599 returns gave opposite squared-error effects at that bond (both above 1e-10). In world 905 at frame 187, a trace from 182 helped through the first harmonic but hurt through the second. Normalized projected velocity residual was .10237. The forecast was .18046, dropping to −.00253 without the first pair and .08115 without the second.

Next choose a neighbour sharing a cell. In the chosen band maximize absolute contribution minus absolute full forecast, a designed proxy for whether removal could reverse the forecast sign. The selection uses no target. A reversal counts only when the observed and predicted residuals involved exceed 1e-10 in magnitude.

| Read | Reversals | Corrected | Spoiled |
|---|---:|---:|---:|
| Other than dominant band | 386 | 201 | 185 |
| Dominant band | 494 | 268 | 226 |
| Always first | 460 | 248 | 212 |
| Always second | 420 | 221 | 199 |
| Strongest neighbour by total trace impact, dominant band | 106 | 57 | 49 |
| Uniform neighbour and band, expectation | 66.3 | 36.1 | 30.2 |

The selector seeks changes by construction. Each choice can ask a different question with different difficulty. More reversals alone establish no accuracy advantage. A next test should hold the receiving seam and scoring question fixed, let local experience choose the addressed band, and swap the addresses without changing the content.
