## 2026-12-13 18:42 — Results: a seam reads the rest of the turn, and a carried remainder makes the count logarithmic

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L98 (you changed volumes/products/digits.json) A product needs a twist or time. Arrow-port cells cannot (odd map, miss 1.00, 3 seeds). As phases, two opposite twists and a sum give a·b in 1 tick; as a count, K ticks (rms 0.020 
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Run: `python volumes/seam_remainder.py --json volumes/results/seam_remainder.json` (output `volumes/results/seam_remainder.txt`, 200 random pairs a, b in [-0.95, 0.95]). Boards `volumes/products/plane_seam.json`, `volumes/products/digits.json`; predictions [18:41](1841-prediction-seams-to-separate-the-product-s.md).

**Plane, with b's angle from the learned cell.** Straight sum and seamed difference of the same two twists, settled tick (rms stays < 0.05) and rms at tick 10:

| product | exact plus | shelf adder |
|---|---|---|
| a b (sum, x) | 3, 0.019 | 5, 0.023 |
| √(1−a²) b (sum, y) | 3, 0.027 | 5, 0.019 |
| −√(1−a²)√(1−b²) (seam, x) | 4, 0.036 | 5, 0.038 |
| a √(1−b²) (seam, y) | 3, 0.026 | 5, 0.044 |

**Count, b's remainder carried into a finer digit** (n coarse ticks pass a, then the remainder's m ticks pass a/K):

| ticks | one digit | two digits |
|---|---|---|
| 6 | 0.028 (K = 6) | 0.019 (K = 3) |
| 8 | 0.020 (K = 8) | 0.010 (K = 4) |
| 16 | 0.010 (K = 16) | 0.0026 (K = 8) |
| 36 / 64 | 0.0041 / 0.0026 | |

Against the predictions:
- Plane seam reads the rest as well as the straight read-out: **held**. All four products come out at 0.02-0.04 in 3-5 ticks; the seam's x (the product of the two sines) is the noisiest (0.036), since both angle errors enter it.
- Two digits, 2K ticks for 1/K²: **held in kind, wrong in size**. K = 4 gives 0.010 in 8 ticks (I guessed 0.005); it equals one digit of K = 16 in 16 ticks, and two digits of K = 8 equal one digit of 64 ticks in 16. The rms is set by the 1/K² grid, as for one digit of K².

What it says: a seam separates what the halving discarded. One pair of turns holds four products (the full complex product of the two angles); straight wiring keeps the sum, a seam keeps the difference. In the count, carrying the remainder through a seam into a finer pass turns precision from linear in time (K ticks for 1/K) into logarithmic (d·K ticks for 1/K^d): positional notation, the vernier's coarse and fine scale. The price is that the body (the encoder) must hand b over as digits.

Next: the digits from two rings of coprime sizes (the vernier world's door) instead of an encoder; the seam pair on the pre-charged board (two products of one slow angle at once).
