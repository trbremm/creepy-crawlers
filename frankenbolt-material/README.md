# One material law for heading, dents and Aster

The T1 tissue is one linear field with one sign per spring (`mendel/material_law.py`):

- **Heading**: the sum of the oriented spring arrows (PR 428, L220). Transplanting 38 seam maps into a fresh Aster brain: within 0.12 deg.
- **Dents**: a seam is a latch on load L = (M - I) K u, its familiarity contrast (PR 429, L218). Silence keeps a dent while the resting load stays under the bar.
- **Aster** writes its strain through the sign, so its own term loads a spring by d_k x_k whatever the sign: positive x buzzes, negative x locks (own term only; neighbours also push, so 12-18 "locked" springs still turned).
- **The clock** (new): the hypercloud's delayed push back, x' = -a x - k x(t - lag), turns rest into a ~1 s rhythm when k > a and lag > tau_c (`cloud_loop`). A rhythm common to all bends loads nothing; only its uneven part writes. Dents last while resting load + that uneven swing stay under the bar.

| file | what |
|---|---|
| `results.json` | `python -m pandora.material_law frankenbolt-material`: headings, silence and unanswered pushes in shipped Aster |
| `cloud.json` | `--cloud`: restoring sweep 0.2-2.4 (newborn, two pushes) and the erasing edge 1.6-2.4 |
| `quiet.json` | `--quiet`: Aster with the push back at 0.8, silence and unanswered pushes |

Logs: `log/2026-12-16/2227-…` (predictions and first run), `2235-…` (diagnosis, the clock, two edges). The toy is `docs/frankenbolt/dents.html` ("Aster's tissue"), replayed exactly by `node frankenbolt-dents/check_toy.mjs`.

One genome, births differing by millionths: counts are histories, not animals. Nothing here has run on the real ball.
