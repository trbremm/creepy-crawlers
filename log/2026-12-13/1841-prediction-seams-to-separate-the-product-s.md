## 2026-12-13 18:41 — Prediction: seams to separate the product's remainder


Owner 18:40: "Seams could be interesting to separate the remainder". Two readings, both tried (seam = half-turn on one branch, finding 7: a seam turns a loop's carry over; a twisted branch is a NOT):
1. **Plane**: halving the sum of the two twists keeps cos α cos β = a b and throws away the rest. A seam (scale −1) on the down branch gives the difference instead: up − down = (−2 sin α sin β, 2 cos α sin β). Straight and seamed together carry all four products of (cos, sin) pairs: a b, √(1−a²) b, a √(1−b²), √(1−a²)√(1−b²). Prediction: exact (geometry); with the learned cell and adder, the seamed read-out as good as the straight one (about 0.02 after 4 ticks). The remainder is the part of the turn the product did not use, and a seam reads it.
2. **Count**: rounding |b| to n/K leaves a remainder r = K|b| − n. Carry it through a seam into a second, finer pass where each firing tick lets a/K in: two digits of K ticks each. Prediction: 2K ticks for precision 1/K² (K = 4: 8 ticks, rms about 0.005, better than one pass of K = 16 at 16 ticks, 0.010). The digits must come from the encoder (the body), as the count's ticks did.
Lookup: L98 (twist), L03 (arrows at 0.4), seams = finding 7 in CLAUDE.md.
