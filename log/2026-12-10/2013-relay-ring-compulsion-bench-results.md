## 2026-12-10 20:13 — Relay-ring compulsion bench results

[Fixed protocol](2011-pre-run-protocol-for-a-compulsion-from-a-relay.md). Ran the structural arm first and saved it before starting the delayed-credit arm. Cloud CPU, Python 3.12.14 and PyTorch 2.15.0+cpu. The new `memory/compulsion_probe.py` reuses `latch.Ring`; no training and no change to the shelf parts. Run with `/workspace/work/motor-venv/bin/python memory/compulsion_probe.py structural` and then repeat with `credit`.

| Density | Open structure | Even structure | Half-turn structure | Delayed credit, even |
|---|---:|---:|---:|---:|
| ½× | 0/54 | 20/54 | 0/54 | 42/54 |
| 1× | 0/54 | 42/54 | 0/54 | 42/54 |
| 2× | 0/54 | 42/54 | 0/54 | 43/54 |
| 3× | 0/54 | 42/54 | 0/54 | 48/54 |
| Total | 0/216 | 146/216 | 0/216 | 175/216 |

The denominator counts relay, length, layout seed and assignment combinations. Each row represents matched signal variants. Layout seeds repeat the stock geometry at 1×. Both stages required at least 80% at every density, so both miss. For delayed credit, 43/54 at 2× is 79.63%.

**Structure.** The even ring passed the post-brake rebound check in 212/216, beat the matched open ring by the specified margin in 212/216, and met the brake check with exactly the same latent trajectory in 216/216. Median post-brake trace was 0.4094 (open −0.0035, half-turn −0.0789). Braking is a hand-built readout multiplier, so unchanged latent state verifies the separation in this wiring. It does not show that an inhibitory volume can learn that separation. Just 162/216 met the later fading criterion and 161/216 met the overlapping-input criterion. The full structural bar was met in 67/72, 43/72 and 36/72 cases for 4, 8 and 16 slices. Relay variants s2 / s3 / dens_norm_s1 scored 61/72, 23/72 and 62/72 respectively. Open passed buildup in 216/216, so buildup by itself is insufficient evidence of recirculating memory.

**Credit.** All 216 matched cases selected the intended act and had exactly zero change on the untaken, blocked and withheld paths versus neutral outcome. Median change in the taken channel was −0.14133 after negative surprise and +0.11873 after positive surprise. Under the required minimum magnitude, 4 negative and 41 positive responses missed (4 overlap). The full credit bar was met in 69/72, 58/72 and 48/72 cases for 4, 8 and 16 slices. Fixed payoff and eligibility means this checks a designed join and its sensitivity, without inferring an error signal or measuring a bodily outcome.

**Verification.** Checked unique matching keys for 648 structural rows and 216 credit rows. Independently replayed 18 structural rows and six credit rows with exact matches. The existing `node docs/memory/check.js` Python/JS reference checks still pass.

**Raw outputs.** [Structural](../../memory/results/compulsion_structural_20261210T191201152946Z.json) and [credit](../../memory/results/compulsion_credit_20261210T191230256815Z.json). SHA-256 respectively `508377f25f92d730cec55d4dea33d0a94c393566b591fcc8101c6eea90b142a0` and `e79101506df47015224f59ecbe4e14fff0776813bd044325ae7668ae033cbe67`.

**Next.** The shorter rings passed more often, and one relay lineage accounted for most misses. Test whether gain and leakage distributed along the return path can preserve trace magnitude and keep room for both reinforcement and cancellation across lengths. Keep the outcome join fixed for that comparison.
